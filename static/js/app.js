// LoadMind Analytics - Frontend JavaScript

// API Base URL
const API_BASE = '/api';

// State
let currentData = null;
let currentAnalysis = null;
let currentForecast = null;
let currentUser = null;
let supportChatHistory = [];
let supportChatInitialized = false;

const PLOT_LAYOUT_BASE = {
    paper_bgcolor: '#141f31',
    plot_bgcolor: '#141f31',
    font: { color: '#eef4ff' },
    margin: { t: 48, r: 20, b: 48, l: 48 }
};

const PLOT_CONFIG = {
    responsive: true,
    displayModeBar: false,
    scrollZoom: false
};

const I18N = window.LoadMindI18N || {};

function detectInitialLanguage() {
    const browserLang = navigator.language || navigator.userLanguage || 'en';
    return browserLang.toLowerCase().startsWith('uk') ? 'uk' : 'en';
}

let currentLang = localStorage.getItem('loadmind-lang') || detectInitialLanguage();

function getLocaleCode() {
    return currentLang === 'en' ? 'en-US' : 'uk-UA';
}

function t(path, params = {}) {
    const value = path.split('.').reduce((accumulator, key) => accumulator?.[key], I18N[currentLang])
        ?? path.split('.').reduce((accumulator, key) => accumulator?.[key], I18N.uk)
        ?? path;

    if (typeof value !== 'string') {
        return path;
    }

    return value.replace(/\{(\w+)\}/g, (_, key) => params[key] ?? '');
}

function localizeServerMessage(message) {
    if (!message || typeof message !== 'string') {
        return message;
    }

    const normalized = message.trim();
    const lower = normalized.toLowerCase();

    const exactMap = {
        'authentication required': t('status.authRequired'),
        'no data loaded': t('status.noDataLoaded'),
        'no data loaded yet': t('status.noDataLoaded'),
        'no file provided': t('status.noFileProvided'),
        'no file selected': t('status.noFileSelected'),
        'need at least 3 data points': t('status.needMoreData'),
        'account is blocked': currentLang === 'en' ? 'Account is blocked' : 'Акаунт заблоковано',
        'admin access required': currentLang === 'en' ? 'Admin access required' : 'Потрібен доступ адміністратора',
        'you cannot block your own admin account': currentLang === 'en' ? 'You cannot block your own admin account' : 'Не можна блокувати власний адмін-акаунт',
        'endpoint not found': t('status.endpointNotFound'),
        'internal server error': t('status.internalServerError'),
        'invalid email or password': t('status.loginFailed')
    };

    if (exactMap[lower]) {
        return exactMap[lower];
    }

    if (lower.startsWith('unsupported file format')) {
        return `${t('status.unsupportedFileFormat')}: ${normalized.split(':')[1]?.trim() || ''}`.trim();
    }

    if (lower.startsWith('missing required fields')) {
        return currentLang === 'en' ? normalized : normalized.replace('Missing required fields', "Відсутні обов'язкові поля");
    }

    if (lower.startsWith('failed to register')) {
        return currentLang === 'en' ? normalized : normalized.replace('Failed to register', 'Помилка реєстрації');
    }

    if (lower.startsWith('failed to login')) {
        return currentLang === 'en' ? normalized : normalized.replace('Failed to login', 'Помилка входу');
    }

    return normalized;
}

function setText(selector, value) {
    const node = document.querySelector(selector);
    if (node) {
        node.textContent = value;
    }
}

function setHTML(selector, value) {
    const node = document.querySelector(selector);
    if (node) {
        node.innerHTML = value;
    }
}

function setPlaceholder(selector, value) {
    const node = document.querySelector(selector);
    if (node) {
        node.setAttribute('placeholder', value);
    }
}

function animateHeroReadinessArc(targetScore) {
    const gauge = document.querySelector('.hero-readiness-gauge');
    if (!gauge) return;

    const normalizedTarget = Math.max(0, Math.min(100, Number(targetScore) || 0));
    const previous = Number(gauge.dataset.readinessScore || 0);
    const start = performance.now();
    const duration = 720;

    function frame(now) {
        const progress = Math.min((now - start) / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3);
        const current = previous + (normalizedTarget - previous) * eased;

        gauge.style.setProperty('--readiness-progress', current.toFixed(2));
        gauge.style.setProperty('--readiness-angle', `${(current * 1.8).toFixed(2)}deg`);

        if (progress < 1) {
            requestAnimationFrame(frame);
        }
    }

    gauge.dataset.readinessScore = String(normalizedTarget);
    requestAnimationFrame(frame);
}

function initHeroSpotlightMotion() {
    const spotlight = document.querySelector('.hero-spotlight');
    const shell = spotlight?.querySelector('.hero-spotlight-shell');
    if (!spotlight || !shell) return;

    spotlight.addEventListener('mousemove', (event) => {
        const rect = spotlight.getBoundingClientRect();
        const x = (event.clientX - rect.left) / rect.width;
        const y = (event.clientY - rect.top) / rect.height;

        const tiltY = (x - 0.5) * 10;
        const tiltX = (0.5 - y) * 8;
        shell.style.setProperty('--hero-tilt-y', `${tiltY.toFixed(2)}deg`);
        shell.style.setProperty('--hero-tilt-x', `${tiltX.toFixed(2)}deg`);
        shell.style.setProperty('--hero-shine-x', `${(x * 100).toFixed(1)}%`);
        shell.style.setProperty('--hero-shine-y', `${(y * 100).toFixed(1)}%`);
    });

    spotlight.addEventListener('mouseleave', () => {
        shell.style.setProperty('--hero-tilt-y', '0deg');
        shell.style.setProperty('--hero-tilt-x', '0deg');
        shell.style.setProperty('--hero-shine-x', '50%');
        shell.style.setProperty('--hero-shine-y', '18%');
    });
}

function updateLangButtons() {
    document.querySelectorAll('[data-lang-toggle]').forEach(button => {
        button.classList.toggle('active', button.getAttribute('data-lang-toggle') === currentLang);
        button.textContent = t(`lang.${button.getAttribute('data-lang-toggle') === 'en' ? 'english' : 'ukrainian'}`);
    });
}

function applyLanguage() {
    document.documentElement.lang = currentLang;
    document.body.setAttribute('data-lang', currentLang);
    document.title = t('appTitle');

    setHTML('.live-badge', `<span class="pulse-dot"></span>${t('nav.live')}`);
    setHTML('.navbar-nav .nav-link[data-page="home"]', `<i class="bi bi-house"></i> ${t('nav.home')}`);
    setHTML('.navbar-nav .nav-link[data-page="import"]', `<i class="bi bi-smartwatch"></i> ${t('nav.import')}`);
    setHTML('.navbar-nav .nav-link[data-page="profile"]', `<i class="bi bi-person-badge"></i> ${t('nav.profile')}`);
    setHTML('.navbar-nav .nav-link[data-page="analysis"]', `<i class="bi bi-graph-up"></i> ${t('nav.analysis')}`);
    setHTML('.navbar-nav .nav-link[data-page="forecast"]', `<i class="bi bi-magic"></i> ${t('nav.forecast')}`);
    setHTML('.navbar-nav .nav-link[data-page="recommendations"]', `<i class="bi bi-lightbulb"></i> ${t('nav.recommendations')}`);
    setHTML('.navbar-nav .nav-link[data-page="support"]', `<i class="bi bi-robot"></i> ${t('nav.support')}`);
    setHTML('.navbar-nav .nav-link[data-page="admin"]', `<i class="bi bi-shield-lock"></i> ${currentLang === 'en' ? 'Admin' : 'Адмін'}`);
    setText('#logoutBtn', t('nav.logout'));

    setText('#auth-shell h2', t('auth.title'));
    setText('#auth-shell .auth-subtitle', t('auth.subtitle'));
    setText('#login-tab', t('auth.login'));
    setText('#register-tab', t('auth.register'));
    setText('label[for="loginEmail"]', t('auth.email'));
    setText('label[for="loginPassword"]', t('auth.password'));
    setText('label[for="registerUsername"]', t('auth.name'));
    setText('label[for="registerEmail"]', t('auth.email'));
    setText('label[for="registerPassword"]', t('auth.password'));
    setText('#login-pane .btn', t('auth.loginBtn'));
    setText('#register-pane .btn', t('auth.registerBtn'));
    setPlaceholder('#loginEmail', t('auth.emailPlaceholder'));
    setPlaceholder('#loginPassword', t('auth.passwordPlaceholder'));
    setPlaceholder('#registerUsername', t('auth.namePlaceholder'));
    setPlaceholder('#registerEmail', t('auth.emailPlaceholder'));
    setPlaceholder('#registerPassword', t('auth.registerPasswordPlaceholder'));

    setText('#home h1', t('hero.title'));
    setText('#home .lead', t('hero.subtitle'));
    const heroKpis = document.querySelectorAll('#home .kpi-chip');
    if (heroKpis[0]) {
        heroKpis[0].querySelector('span').textContent = t('hero.kpi1');
    }
    if (heroKpis[1]) {
        heroKpis[1].querySelector('span').textContent = t('hero.kpi2');
    }
    if (heroKpis[2]) {
        heroKpis[2].querySelector('span').textContent = t('hero.kpi3');
    }
    setText('.hero-spotlight-title', t('hero.spotlightTitle'));
    const heroMiniLabels = document.querySelectorAll('.hero-mini-stat small');
    if (heroMiniLabels[0]) heroMiniLabels[0].textContent = t('hero.miniReadiness');
    if (heroMiniLabels[1]) heroMiniLabels[1].textContent = t('hero.miniSleep');
    if (heroMiniLabels[2]) heroMiniLabels[2].textContent = t('hero.miniActivity');
    if (heroMiniLabels[3]) heroMiniLabels[3].textContent = t('hero.miniCycleDay');
    setText('#hero-readiness-label', t('hero.readinessReady'));
    setText('#hero-readiness-copy', t('hero.copyReady'));
    setText('#hero-readiness-note', t('hero.noteReady'));
    setText('#hero-bottom-metric-title', t('hero.bottomSleep'));
    setText('#hero-bottom-metric-value', t('hero.bottomNoData'));
    setText('#hero-tab-left', t('hero.tabCycleTracking'));
    setText('#hero-tab-right', t('hero.tabDaytimeStress'));
    const heroButtons = document.querySelectorAll('#home .d-flex.flex-wrap.gap-2 .btn');
    if (heroButtons[0]) {
        heroButtons[0].innerHTML = '<i class="bi bi-smartwatch"></i> ' + t('hero.connect');
    }
    if (heroButtons[1]) {
        heroButtons[1].innerHTML = '<i class="bi bi-lightning-charge"></i> ' + t('hero.demo');
    }
    setHTML('#home .feature-card .card-title', `<i class="bi bi-activity"></i> ${t('hero.sourcesTitle')}`);
    const heroSources = document.querySelectorAll('#home .feature-card .card-text');
    if (heroSources[0]) heroSources[0].textContent = t('hero.source1');
    if (heroSources[1]) heroSources[1].textContent = t('hero.source2');
    if (heroSources[2]) heroSources[2].textContent = t('hero.source3');

    const featureCards = document.querySelectorAll('#home .feature-item');
    if (featureCards[0]) {
        featureCards[0].querySelector('h5').textContent = t('features.smartwatch');
        featureCards[0].querySelector('p').textContent = t('features.smartwatchDesc');
    }
    if (featureCards[1]) {
        featureCards[1].querySelector('h5').textContent = t('features.analysis');
        featureCards[1].querySelector('p').textContent = t('features.analysisDesc');
    }
    if (featureCards[2]) {
        featureCards[2].querySelector('h5').textContent = t('features.forecast');
        featureCards[2].querySelector('p').textContent = t('features.forecastDesc');
    }
    if (featureCards[3]) {
        featureCards[3].querySelector('h5').textContent = t('features.recommendations');
        featureCards[3].querySelector('p').textContent = t('features.recommendationsDesc');
    }

    setText('#home-stats h3.mb-4', t('stats.title'));
    const homeStatLabels = document.querySelectorAll('#home-stats .stat-card h6');
    if (homeStatLabels[0]) homeStatLabels[0].textContent = t('stats.sessions');
    if (homeStatLabels[1]) homeStatLabels[1].textContent = t('stats.avgHr');
    if (homeStatLabels[2]) homeStatLabels[2].textContent = t('stats.duration');
    if (homeStatLabels[3]) homeStatLabels[3].textContent = t('stats.steps');

    setHTML('#import .section-title', `<i class="bi bi-smartwatch"></i> ${t('import.title')}`);
    setText('#import .text-secondary', t('import.subtitle'));
    const importCards = document.querySelectorAll('#import .card .card-header h5');
    if (importCards[0]) importCards[0].textContent = t('import.uploadTitle');
    if (importCards[1]) importCards[1].textContent = t('import.demoTitle');
    setText('label[for="fileInput"]', t('import.fileLabel'));
    const fileButton = document.getElementById('fileButton');
    const fileNameNode = document.getElementById('fileName');
    if (fileButton) fileButton.textContent = t('import.fileLabel');
    if (fileNameNode && !(fileNameNode.textContent && fileNameNode.textContent.trim())) fileNameNode.textContent = t('status.noFileSelected');
    setText('#import .form-text.text-muted', t('import.fileHelper'));
    // Target upload and demo buttons explicitly (avoid index-based selection)
    const uploadButtonNode = document.querySelector('#import button[onclick="uploadFile()"]');
    const demoButtonNode = document.querySelector('#import button[onclick="loadSampleData()"]');
    if (uploadButtonNode) uploadButtonNode.innerHTML = '<i class="bi bi-cloud-upload"></i> ' + t('import.uploadBtn');
    if (demoButtonNode) demoButtonNode.innerHTML = '<i class="bi bi-lightning"></i> ' + t('import.demoBtn');
    setText('#demoCardText', t('import.demoText'));
    setText('#preview-section h4', t('import.previewTitle'));

    setHTML('#profile .section-title', `<i class="bi bi-person-badge"></i> ${t('profile.title')}`);
    setText('#profile .section-kicker', t('profile.kicker'));
    setText('#profile .header-primary h5', t('profile.editTitle'));
    setText('#profile .header-success h5', t('profile.workoutTitle'));
    setText('label[for="profileUsername"]', t('auth.name'));
    setText('label[for="profileEmail"]', t('auth.email'));
    setText('label[for="profileAge"]', currentLang === 'en' ? 'Age' : 'Вік');
    setText('label[for="profileSex"]', currentLang === 'en' ? 'Sex' : 'Стать');
    setText('label[for="profileHeight"]', currentLang === 'en' ? 'Height, cm' : 'Ріст, см');
    setText('label[for="profileWeight"]', currentLang === 'en' ? 'Weight, kg' : 'Вага, кг');
    setText('label[for="profileBpSys"]', currentLang === 'en' ? 'Systolic BP' : 'Тиск сист.');
    setText('label[for="profileBpDia"]', currentLang === 'en' ? 'Diastolic BP' : 'Тиск діаст.');
    setText('label[for="profileRestHr"]', currentLang === 'en' ? 'Resting HR' : 'Пульс у спокої');
    setText('label[for="profileHrv"]', 'HRV baseline');
    setText('#profile-role-label', currentLang === 'en' ? 'Role' : 'Роль');
    setText('#profile-status-label', currentLang === 'en' ? 'Account status' : 'Статус акаунта');
    setText('#profile-admin-label', currentLang === 'en' ? 'Access' : 'Доступ');
    setText('#profile-bmi-label', t('profile.bmi'));
    setText('#profile-bp-label', t('profile.bloodPressure'));
    setText('#profile-resting-hr-label', t('profile.restingHr'));
    setHTML('#profile button[onclick="saveProfile()"]', `<i class="bi bi-save"></i> ${t('profile.saveBtn')}`);
    setHTML('#profile button[onclick="loadProfileData()"]', `<i class="bi bi-arrow-clockwise"></i> ${t('profile.refreshBtn')}`);
    setHTML('#profile button[onclick="addWorkout()"]', `<i class="bi bi-plus-circle"></i> ${t('profile.workoutBtn')}`);
    setHTML('#profile button[onclick="prefillWorkoutDate()"]', `<i class="bi bi-calendar2-event"></i> ${t('profile.todayBtn')}`);
    const profileSex = document.getElementById('profileSex');
    if (profileSex) {
        profileSex.options[0].text = currentLang === 'en' ? '-' : '-';
        profileSex.options[1].text = currentLang === 'en' ? 'Male' : 'Чоловіча';
        profileSex.options[2].text = currentLang === 'en' ? 'Female' : 'Жіноча';
        profileSex.options[3].text = currentLang === 'en' ? 'Other' : 'Інша';
    }

    setText('label[for="workoutName"]', t('workout.name'));
    setText('label[for="workoutType"]', t('workout.type'));
    setText('label[for="workoutDate"]', t('workout.date'));
    setText('label[for="workoutIntensity"]', t('workout.intensity'));
    setText('label[for="workoutHr"]', t('workout.heartRate'));
    setText('label[for="workoutDuration"]', t('workout.duration'));
    setText('label[for="workoutSteps"]', t('workout.steps'));
    setText('label[for="workoutDistance"]', t('workout.distance'));
    setText('label[for="workoutCalories"]', t('workout.calories'));
    setText('label[for="workoutNotes"]', t('workout.notes'));
    const workoutType = document.getElementById('workoutType');
    if (workoutType) {
        workoutType.options[0].text = t('workout.running');
        workoutType.options[1].text = t('workout.walking');
        workoutType.options[2].text = t('workout.biking');
        workoutType.options[3].text = t('workout.gym');
        workoutType.options[4].text = t('workout.other');
    }
    const workoutIntensity = document.getElementById('workoutIntensity');
    if (workoutIntensity) {
        workoutIntensity.options[0].text = t('workout.low');
        workoutIntensity.options[1].text = t('workout.medium');
        workoutIntensity.options[2].text = t('workout.high');
    }

    setHTML('#admin .section-title', `<i class="bi bi-shield-lock"></i> ${currentLang === 'en' ? 'Admin panel' : 'Адмін-панель'}`);
    setText('#admin .section-kicker', currentLang === 'en'
        ? 'Manage users, block or delete profiles, and monitor activity.'
        : 'Керуйте користувачами, блокуйте або видаляйте профілі та моніторте активність.');

    setHTML('#analysis .section-title', `<i class="bi bi-graph-up"></i> ${t('analysis.title')}`);
    setText('#analysis .section-kicker', t('analysis.kicker'));
    const analysisLabels = document.querySelectorAll('#analysis .stat-card h6');
    if (analysisLabels[0]) analysisLabels[0].textContent = t('analysis.sessions');
    if (analysisLabels[1]) analysisLabels[1].textContent = t('analysis.avgHr');
    if (analysisLabels[2]) analysisLabels[2].textContent = t('analysis.duration');
    if (analysisLabels[3]) analysisLabels[3].textContent = t('analysis.load');
    const analysisHeaders = document.querySelectorAll('#analysis .chart-card .card-header');
    if (analysisHeaders[0]) analysisHeaders[0].textContent = t('analysis.chartHr');
    if (analysisHeaders[1]) analysisHeaders[1].textContent = t('analysis.chartDuration');
    if (analysisHeaders[2]) analysisHeaders[2].textContent = t('analysis.chartSteps');
    if (analysisHeaders[3]) analysisHeaders[3].textContent = t('analysis.chartIntensity');
    setText('#analysis .indicator-summary-card .card-header', t('analysis.coverageTitle'));
    setText('#analysis .recovery-summary-card .card-header', t('analysis.recoveryTitle'));
    setText('#indicator-coverage-note', t('analysis.coverageIntro'));
    setText('#recovery-readiness-label', t('analysis.readinessLabel'));
    setText('#recovery-sleep-label', t('analysis.sleepLabel'));
    setText('#recovery-hrv-label', t('analysis.hrvLabel'));
    setText('#recovery-resting-hr-label', t('analysis.restingHrLabel'));
    setText('#analysis .insights-panel .card-header', t('analysis.insightsTitle'));
    const insightLabels = document.querySelectorAll('#analysis .insight-label');
    if (insightLabels[0]) insightLabels[0].lastChild.textContent = t('analysis.risk');
    if (insightLabels[1]) insightLabels[1].lastChild.textContent = t('analysis.focus');
    if (insightLabels[2]) insightLabels[2].lastChild.textContent = t('analysis.trend');
    setText('#analysis .data-note-card .card-header', t('analysis.qualityTitle'));
    setText('#analysis .data-note-card .card-body .text-secondary', t('analysis.qualityNote'));
    setText('#forecast .forecast-support-card .card-header', t('forecast.minimumTitle'));
    setText('#forecast-data-note', t('forecast.dataNote'));
    setText('#forecast-extra-groups-title', t('forecast.extraGroupsTitle'));
    setText('#forecast .profile-effect-card .card-header', t('forecast.profileEffectTitle'));
    setText('#forecast-profile-factor-label', t('forecast.profileFactorLabel'));
    setText('#forecast-profile-recovery-label', t('forecast.profileRecoveryDaysLabel'));
    setText('#forecast-profile-risk-label', t('forecast.profileRiskLevelLabel'));
    setText('#forecast-profile-flags-title', t('forecast.profileFlagsTitle'));
    setText('#forecast-outlook-title', t('forecast.outlookTitle'));
    setText('#forecast-health-label', t('forecast.healthLabel'));
    setText('#forecast-training-label', t('forecast.trainingLabel'));
    setText('#forecast-load-change-label', t('forecast.loadChangeLabel'));
    setText('#forecast-overload-label', t('forecast.overloadLabel'));
    setText('#forecast-hr-label', t('forecast.heartRateLabel'));
    setText('#forecast-calories-label', t('forecast.caloriesLabel'));
    setText('#forecast-weight-label', t('forecast.weightTrendLabel'));
    setText('#forecast-meals-label', t('forecast.mealsLabel'));
    setText('#forecast-next-actions-title', t('forecast.nextActionsTitle'));
    setText('#recommendations .recommendations-support-card .card-header', t('recommendations.coverageTitle'));
    setText('#recommendations-data-note', t('recommendations.coverageIntro'));
    setText('#recommendations .profile-effect-card .card-header', t('recommendations.profileEffectTitle'));
    setText('#recommendations-profile-note', t('recommendations.profileEffectNote'));

    setHTML('#forecast .section-title', `<i class="bi bi-magic"></i> ${t('forecast.title')}`);
    setText('#forecast .section-kicker', t('forecast.kicker'));
    const forecastHeaders = document.querySelectorAll('#forecast .card .card-header h5, #forecast .card .card-header');
    if (forecastHeaders[0]) forecastHeaders[0].textContent = t('forecast.paramsTitle');
    setText('label[for="modelSelect"]', t('forecast.model'));
    setText('label[for="daysSelect"]', t('forecast.period'));
    setHTML('#forecast button[onclick="generateForecast()"]', `<i class="bi bi-play"></i> ${t('forecast.generate')}`);
    setText('#forecast-empty h5', t('forecast.emptyTitle'));
    setText('#forecast-empty p', t('forecast.emptyText'));
    const forecastLabels = document.querySelectorAll('#forecast-results .stat-card h6');
    if (forecastLabels[0]) forecastLabels[0].textContent = t('forecast.predictedLoad');
    if (forecastLabels[1]) forecastLabels[1].textContent = t('forecast.category');
    if (forecastLabels[2]) forecastLabels[2].textContent = t('forecast.accuracy');
    setText('.forecast-scenarios-card .card-header', t('forecast.scenariosTitle'));
    const scenarioLabels = document.querySelectorAll('.scenario-label');
    if (scenarioLabels[0]) scenarioLabels[0].textContent = t('forecast.conservative');
    if (scenarioLabels[1]) scenarioLabels[1].textContent = t('forecast.baseline');
    if (scenarioLabels[2]) scenarioLabels[2].textContent = t('forecast.aggressive');
    const forecastChartHeader = document.getElementById('chart-forecast')?.closest('.card')?.querySelector('.card-header');
    if (forecastChartHeader) forecastChartHeader.textContent = t('forecast.chartTitle');

    setHTML('#recommendations .section-title', `<i class="bi bi-chat-dots"></i> ${t('recommendations.title')}`);
    setHTML('#recs-title-personal', `<i class="bi bi-person-check"></i> ${t('recommendations.personal')}`);
    setHTML('#recs-title-recovery', `<i class="bi bi-heart"></i> ${t('recommendations.recovery')}`);
    setHTML('#recs-title-intensity', `<i class="bi bi-lightning"></i> ${t('recommendations.intensity')}`);
    setHTML('#recs-title-volume', `<i class="bi bi-graph-up"></i> ${t('recommendations.volume')}`);

    setHTML('#support-title', `<i class="bi bi-robot"></i> ${t('support.title')}`);
    setText('#support-kicker', t('support.kicker'));
    setText('#support-chat-header', t('support.chatHeader'));
    setHTML('#support-clear-btn', `<i class="bi bi-trash3"></i> ${t('support.clearBtn')}`);
    setPlaceholder('#support-chat-input', t('support.placeholder'));
    setHTML('#support-send-btn', `<i class="bi bi-send"></i> ${t('support.sendBtn')}`);

    setText('.footer .mb-0', t('footer'));
    updateLangButtons();

    if (document.getElementById('support')?.classList.contains('active')) {
        renderSupportSuggestions();
    }

    if (currentData) {
        updateHomeStats();
    }

    if (currentData && document.getElementById('analysis')?.classList.contains('active')) {
        loadAnalysis();
    }

    if (currentForecast && !document.getElementById('forecast-results')?.classList.contains('d-none')) {
        renderForecastResults(currentForecast);
    }

    if (currentData && document.getElementById('recommendations')?.classList.contains('active')) {
        loadRecommendations();
    }
}

function setLanguage(lang) {
    if (!I18N[lang]) return;
    currentLang = lang;
    localStorage.setItem('loadmind-lang', lang);
    applyLanguage();

    // Ensure the custom file button updates immediately when switching language
    const fileButton = document.getElementById('fileButton');
    if (fileButton) {
        fileButton.textContent = t('import.fileLabel');
    }
}
    // Also update upload/demo buttons in case they were rendered or changed after applyLanguage
    const uploadButtonNode = document.querySelector('#import button[onclick="uploadFile()"]');
    const demoButtonNode = document.querySelector('#import button[onclick="loadSampleData()"]');
    if (uploadButtonNode) uploadButtonNode.innerHTML = '<i class="bi bi-cloud-upload"></i> ' + t('import.uploadBtn');
    if (demoButtonNode) demoButtonNode.innerHTML = '<i class="bi bi-lightning"></i> ' + t('import.demoBtn');

function getPlotLayout(title, xTitle, yTitle) {
    return {
        ...PLOT_LAYOUT_BASE,
        title,
        xaxis: { title: xTitle, gridcolor: '#263248' },
        yaxis: { title: yTitle, gridcolor: '#263248' }
    };
}

function renderPlot(targetId, traces, layout) {
    const container = document.getElementById(targetId);
    if (container) {
        container.classList.remove('chart-ready');
        container.classList.add('chart-loading');
    }

    Plotly.react(targetId, traces, layout, PLOT_CONFIG).then(() => {
        if (container) {
            container.classList.remove('chart-loading');
            container.classList.add('chart-ready');
        }
    });
}

function primeChartLoading(targetIds) {
    targetIds.forEach(id => {
        const node = document.getElementById(id);
        if (!node) return;
        node.classList.remove('chart-ready');
        node.classList.add('chart-loading');
    });
}

function animateValue(elementId, endValue, options = {}) {
    const node = document.getElementById(elementId);
    if (!node) return;

    const {
        prefix = '',
        suffix = '',
        duration = 520,
        decimals = 0
    } = options;

    const startValue = 0;
    const startTime = performance.now();

    function frame(now) {
        const progress = Math.min((now - startTime) / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3);
        const current = startValue + (endValue - startValue) * eased;
        node.textContent = `${prefix}${current.toLocaleString('uk-UA', { minimumFractionDigits: decimals, maximumFractionDigits: decimals })}${suffix}`;
        if (progress < 1) {
            requestAnimationFrame(frame);
        }
    }

    requestAnimationFrame(frame);
}

function setInsightTone(level) {
    const riskIcon = document.getElementById('insight-risk-icon');
    if (!riskIcon) return;

    riskIcon.classList.remove('tone-safe', 'tone-mid', 'tone-high');

    if (level === 'high') {
        riskIcon.classList.add('tone-high');
        riskIcon.innerHTML = '<i class="bi bi-exclamation-triangle"></i>';
    } else if (level === 'mid') {
        riskIcon.classList.add('tone-mid');
        riskIcon.innerHTML = '<i class="bi bi-shield-exclamation"></i>';
    } else {
        riskIcon.classList.add('tone-safe');
        riskIcon.innerHTML = '<i class="bi bi-shield-check"></i>';
    }
}

function buildAnalysisInsights(analysis) {
    const avgHr = analysis.heart_rate?.avg || 0;
    const load = analysis.training_load || 0;
    const highIntensity = analysis.intensity_distribution?.high || 0;
    const readiness = analysis.recovery?.readiness_score || 0;

    let riskText = t('analysis.riskLow');
    let riskLevel = 'low';
    if (readiness > 0 && readiness < 45) {
        riskText = t('analysis.riskHigh');
        riskLevel = 'high';
    } else if (load > 75 || highIntensity > 35 || avgHr > 165) {
        riskText = t('analysis.riskHigh');
        riskLevel = 'high';
    } else if (load > 45 || highIntensity > 20 || avgHr > 150) {
        riskText = t('analysis.riskMid');
        riskLevel = 'mid';
    }

    let focusText = t('analysis.focusBase');
    if (highIntensity > 30) {
        focusText = t('analysis.focusReduce');
    } else if (avgHr < 130) {
        focusText = t('analysis.focusAdd');
    }

    const trendText = load > 55
        ? t('analysis.trendUp')
        : t('analysis.trendStable');

    return { riskText, focusText, trendText, riskLevel };
}

function getIndicatorLabel(field) {
    const labels = {
        heart_rate: t('analysis.indicators.heartRate'),
        resting_heart_rate: t('analysis.indicators.restingHeartRate'),
        max_heart_rate: t('analysis.indicators.maxHeartRate'),
        hrv: t('analysis.indicators.hrv'),
        steps: t('analysis.indicators.steps'),
        distance: t('analysis.indicators.distance'),
        duration: t('analysis.indicators.duration'),
        workout_count: t('analysis.indicators.workoutCount'),
        calories: t('analysis.indicators.calories'),
        activity_type: t('analysis.indicators.activityType'),
        sleep: t('analysis.indicators.sleep'),
        sleep_quality: t('analysis.indicators.sleepQuality'),
        sleep_rem: t('analysis.indicators.sleepRem'),
        sleep_deep: t('analysis.indicators.sleepDeep'),
        recovery_score: t('analysis.indicators.recoveryScore'),
        training_load: t('analysis.indicators.trainingLoad'),
        intensity: t('analysis.indicators.intensity')
    };

    return labels[field] || field;
}

function formatMetricValue(value, suffix = '') {
    if (value === null || value === undefined || Number.isNaN(value)) {
        return '-';
    }
    if (typeof value === 'number') {
        return `${value.toLocaleString('uk-UA', { maximumFractionDigits: 1 })}${suffix}`;
    }
    return `${value}${suffix}`;
}

function localizeProfileRiskFlag(flag) {
    const keyMap = {
        high_bmi: 'profileEffect.flags.highBmi',
        elevated_bmi: 'profileEffect.flags.elevatedBmi',
        high_blood_pressure: 'profileEffect.flags.highBloodPressure',
        high_resting_hr: 'profileEffect.flags.highRestingHr',
        good_recovery_profile: 'profileEffect.flags.goodRecoveryProfile'
    };

    return t(keyMap[flag] || 'profileEffect.flags.unknown');
}

function localizeProfileRecommendation(rec) {
    const recommendationMap = {
        'BMI indicates higher risk. Prioritize moderate intensity and daily mobility work.': 'profileEffect.recommendations.highBmi',
        'BMI is low. Keep intensity moderate and monitor fatigue and recovery closely.': 'profileEffect.recommendations.lowBmi',
        'Blood pressure is elevated. Prefer low-to-moderate sessions and add recovery days.': 'profileEffect.recommendations.highBloodPressure',
        'Resting heart rate is elevated. Reduce load peaks for 2-3 sessions and focus on easy aerobic work.': 'profileEffect.recommendations.highRestingHr',
        'Baseline HRV is low. Increase sleep quality and reduce high-intensity frequency this week.': 'profileEffect.recommendations.lowHrv'
    };

    const key = recommendationMap[rec];
    return key ? t(key) : rec;
}

function localizeTrainingRecommendation(rec) {
    const sourceText = String(rec || '');
    const normalizedText = sourceText
        .replace(/You['’]re/g, 'You are')
        .replace(/You['’]ve/g, 'You have');

    const exactMap = {
        'Insufficient data for recovery analysis. Keep tracking your workouts.': 'recommendations.recoveryInsufficient',
        'Your recent heart rates are very high. Consider adding more recovery days.': 'recommendations.recoveryHighHr',
        'Your training load appears balanced. Keep up the consistent effort!': 'recommendations.recoveryBalanced',
        'Start tracking your workouts to get intensity recommendations.': 'recommendations.intensityStartTracking',
        'Your intensity distribution is well-balanced. Excellent training variety!': 'recommendations.intensityBalanced',
        'Consider aiming for at least 5,000 steps daily for basic activity.': 'recommendations.volumeStepsLow',
        'Excellent step count! You are maintaining very good daily activity.': 'recommendations.volumeStepsHigh',
        'Aim for at least 30 minutes of daily activity.': 'recommendations.volumeDurationLow',
        'Excellent! You are maintaining 60+ minutes of daily activity.': 'recommendations.volumeDurationHigh',
        'Load is expected to remain stable. Continue your current training plan.': 'recommendations.loadMaintain',
        'Complete your profile (weight, blood pressure, resting HR) to unlock more precise personal recommendations.': 'recommendations.personalCompleteProfile',
        'Your high-intensity share is elevated. Add one easy session between hard workouts.': 'recommendations.personalHighIntensityShare',
        'Resting cardiovascular strain may be rising. Keep 1-2 sessions this week in Zone 2.': 'recommendations.personalCardioStrain',
        'Recovery demand is elevated. Plan at least one full recovery day in the next 3 days.': 'recommendations.personalRecoveryDemand',
        'Predicted overload risk is high. Avoid aggressive progression and emphasize recovery quality.': 'recommendations.personalOverloadRisk',
        'Likely weight gain trend. Reduce meal portions by 5-10% and avoid late high-calorie snacks.': 'recommendations.personalWeightGain',
        'Likely energy deficit trend. Add a post-workout protein-carb snack.': 'recommendations.personalEnergyDeficit',
        'Personal signals are stable. Keep your current plan and monitor readiness daily.': 'recommendations.personalStable'
    };

    if (exactMap[normalizedText]) {
        return t(exactMap[normalizedText]);
    }

    const countMatch = sourceText.match(/^(You(?:'|’)?ve had|You have had|Цього тижня у вас) (\d+) sessions this week\. Consider taking a rest day\.|Цього тижня у вас (\d+) сесій\. Варто запланувати день відпочинку\.$/);
    if (countMatch) {
        const count = countMatch[2] || countMatch[3] || '';
        return t('recommendations.recoveryRestDay', { count });
    }

    const longWorkoutMatch = normalizedText === 'Your recent workouts are quite long. Mix in some shorter sessions for variety.';
    if (longWorkoutMatch) {
        return t('recommendations.recoveryLongWorkouts');
    }

    const intensityHigh = normalizedText === 'You are doing a lot of high-intensity training. Mix in more moderate-intensity sessions.';
    if (intensityHigh) {
        return t('recommendations.intensityHigh');
    }

    const intensityLow = normalizedText === 'Most of your training is low-intensity. Gradually increase intensity for better gains.';
    if (intensityLow) {
        return t('recommendations.intensityLow');
    }

    const volumeStepsMid = normalizedText === 'Great! You are averaging 5,000-10,000 steps. Try to increase to 10,000.';
    if (volumeStepsMid) {
        return t('recommendations.volumeStepsMid');
    }

    const volumeDurationMid = normalizedText === 'Good! You are averaging 30-60 minutes. Try to reach 60 minutes for optimal health.';
    if (volumeDurationMid) {
        return t('recommendations.volumeDurationMid');
    }

    const loadReduceMatch = normalizedText.match(/^Load is expected to decrease by ([\d.]+)%\. Consider reducing intensity or duration\.$/);
    if (loadReduceMatch) {
        return t('recommendations.loadReduce', { count: loadReduceMatch[1] });
    }

    const loadIncreaseMatch = normalizedText.match(/^Load is expected to increase by ([\d.]+)%\. You are ready for more challenging workouts\.$/);
    if (loadIncreaseMatch) {
        return t('recommendations.loadIncrease', { count: loadIncreaseMatch[1] });
    }

    const readinessMatch = normalizedText.match(/^Your readiness is low \(([\d.]+)%\)\. Keep the next 24h low-intensity and prioritize sleep\.$/);
    if (readinessMatch) {
        return t('recommendations.personalLowReadiness', { count: readinessMatch[1] });
    }

    return rec;
}

function localizeLoadCategory(category) {
    const normalized = (category || '').toLowerCase();
    if (normalized === 'low') return t('workout.low');
    if (normalized === 'medium') return t('workout.medium');
    if (normalized === 'high') return t('workout.high');
    return category || '-';
}

function localizeProfileRiskLevel(level) {
    const keyMap = {
        low: 'profileEffect.severity.low',
        medium: 'profileEffect.severity.medium',
        high: 'profileEffect.severity.high'
    };

    return t(keyMap[level] || keyMap.low);
}

function localizeHealthOutlookStatus(status) {
    const keyMap = {
        improving: 'forecast.healthImproving',
        stable: 'forecast.healthStable',
        worsening: 'forecast.healthWorsening'
    };

    return t(keyMap[status] || keyMap.stable);
}

function localizeTrainingOutlookStatus(status) {
    const keyMap = {
        intensifying: 'forecast.trainingIntensifying',
        stable: 'forecast.trainingStable',
        deloading: 'forecast.trainingDeloading'
    };

    return t(keyMap[status] || keyMap.stable);
}

function localizeOverloadLevel(level) {
    const keyMap = {
        low: 'forecast.overloadLow',
        medium: 'forecast.overloadMedium',
        high: 'forecast.overloadHigh'
    };

    return t(keyMap[level] || keyMap.medium);
}

function localizeCardioStatus(status) {
    const keyMap = {
        up: 'forecast.cardioUp',
        stable: 'forecast.cardioStable',
        down: 'forecast.cardioDown'
    };

    return t(keyMap[status] || keyMap.stable);
}

function localizeWeightStatus(status) {
    const keyMap = {
        gain: 'forecast.weightGain',
        stable: 'forecast.weightStable',
        loss: 'forecast.weightLoss'
    };

    return t(keyMap[status] || keyMap.stable);
}

function localizeMealAdjustment(status) {
    const keyMap = {
        reduce: 'forecast.mealsReduce',
        maintain: 'forecast.mealsMaintain',
        increase: 'forecast.mealsIncrease'
    };

    return t(keyMap[status] || keyMap.maintain);
}

function getProfileFlagSeverity(flag) {
    if (flag === 'high_blood_pressure' || flag === 'high_resting_hr' || flag === 'high_bmi') {
        return 'high';
    }
    if (flag === 'elevated_bmi') {
        return 'medium';
    }
    if (flag === 'good_recovery_profile') {
        return 'positive';
    }
    return 'medium';
}

function getProfileRiskScore(flags = [], fallbackScore = null) {
    if (typeof fallbackScore === 'number' && Number.isFinite(fallbackScore)) {
        return Math.max(0, Math.min(100, fallbackScore));
    }

    const weightMap = {
        high_blood_pressure: 42,
        high_resting_hr: 28,
        high_bmi: 24,
        elevated_bmi: 14,
        good_recovery_profile: -18
    };

    const rawScore = flags.reduce((sum, flag) => sum + (weightMap[flag] || 10), 0);
    return Math.max(0, Math.min(100, rawScore));
}

function buildProfileRiskState(flags = [], fallbackScore = null) {
    const score = getProfileRiskScore(flags, fallbackScore);
    let level = 'low';
    if (score >= 65) {
        level = 'high';
    } else if (score >= 30) {
        level = 'medium';
    }
    return { score, level };
}

function getRiskIconBySeverity(severity) {
    if (severity === 'high') return 'exclamation-triangle';
    if (severity === 'positive') return 'shield-check';
    return 'exclamation-circle';
}

function renderGauge(targetId, {
    title,
    value,
    min,
    max,
    suffix = '',
    decimals = 0,
    steps = [],
    barColor = '#35a7ff',
    threshold = null
}) {
    const container = document.getElementById(targetId);
    if (!container) return;

    const clampedValue = Math.max(min, Math.min(max, value));

    container.classList.remove('chart-ready');
    container.classList.add('chart-loading');

    const trace = {
        type: 'indicator',
        mode: 'gauge+number',
        value: clampedValue,
        title: {
            text: title,
            font: { size: 13, color: '#c7d5ee' }
        },
        number: {
            suffix,
            valueformat: decimals > 0 ? `.${decimals}f` : '.0f',
            font: { size: 30, color: '#eef4ff' }
        },
        gauge: {
            shape: 'angular',
            axis: {
                range: [min, max],
                tickcolor: '#8ea2c3',
                tickfont: { color: '#a5b7d6', size: 11 }
            },
            bar: {
                color: barColor,
                thickness: 0.34
            },
            bgcolor: 'rgba(10, 16, 26, 0.85)',
            borderwidth: 1,
            bordercolor: 'rgba(159, 177, 202, 0.26)',
            steps,
            threshold: threshold || undefined
        }
    };

    const layout = {
        ...PLOT_LAYOUT_BASE,
        paper_bgcolor: 'rgba(0,0,0,0)',
        plot_bgcolor: 'rgba(0,0,0,0)',
        margin: { t: 44, r: 18, b: 18, l: 18 },
        height: 205
    };

    Plotly.react(targetId, [trace], layout, PLOT_CONFIG).then(() => {
        container.classList.remove('chart-loading');
        container.classList.add('chart-ready');
    });
}

function renderProfileEffectForecast(profileEffect) {
    const factorNode = document.getElementById('forecast-profile-factor');
    const recoveryNode = document.getElementById('forecast-profile-recovery-days');
    const riskLevelNode = document.getElementById('forecast-profile-risk-level');
    const flagsNode = document.getElementById('forecast-profile-flags');
    const hasProfileData = profileEffect?.has_profile_data !== false;
    const factor = profileEffect?.forecast_factor ?? 1;
    const recoveryDelta = profileEffect?.recovery_day_delta ?? 0;
    const flags = profileEffect?.risk_flags || [];
    const fallbackRisk = Number(profileEffect?.profile_risk_index);
    const riskState = buildProfileRiskState(flags, Number.isFinite(fallbackRisk) ? fallbackRisk : null);

    if (factorNode) {
        factorNode.textContent = hasProfileData ? `${factor.toFixed(2)}x` : (currentLang === 'en' ? 'No data' : 'Немає даних');
    }
    if (recoveryNode) {
        recoveryNode.textContent = hasProfileData ? `${recoveryDelta}` : (currentLang === 'en' ? 'No data' : 'Немає даних');
    }
    if (riskLevelNode) {
        riskLevelNode.textContent = hasProfileData ? localizeProfileRiskLevel(riskState.level) : (currentLang === 'en' ? 'No data' : 'Немає даних');
    }

    if (!hasProfileData) {
        const noDataMarkup = `<div class="recommendation-box"><i class="bi bi-info-circle"></i> ${currentLang === 'en' ? 'Profile data is not available yet.' : 'Дані профілю ще недоступні.'}</div>`;
        const factorGauge = document.getElementById('forecast-profile-factor-gauge');
        const recoveryGauge = document.getElementById('forecast-profile-recovery-gauge');
        const riskGauge = document.getElementById('forecast-profile-risk-gauge');
        if (factorGauge) factorGauge.innerHTML = noDataMarkup;
        if (recoveryGauge) recoveryGauge.innerHTML = noDataMarkup;
        if (riskGauge) riskGauge.innerHTML = noDataMarkup;
    } else {
        renderGauge('forecast-profile-factor-gauge', {
            title: t('forecast.profileFactorGaugeTitle'),
            value: factor,
            min: 0.8,
            max: 1.1,
            suffix: 'x',
            decimals: 2,
            barColor: '#35a7ff',
            steps: [
                { range: [0.8, 0.93], color: 'rgba(255, 100, 124, 0.35)' },
                { range: [0.93, 1.02], color: 'rgba(255, 200, 87, 0.30)' },
                { range: [1.02, 1.1], color: 'rgba(84, 242, 194, 0.30)' }
            ]
        });

        renderGauge('forecast-profile-recovery-gauge', {
            title: t('forecast.profileRecoveryGaugeTitle'),
            value: recoveryDelta,
            min: 0,
            max: 3,
            decimals: 0,
            barColor: '#ffc857',
            steps: [
                { range: [0, 1], color: 'rgba(84, 242, 194, 0.30)' },
                { range: [1, 2], color: 'rgba(255, 200, 87, 0.30)' },
                { range: [2, 3], color: 'rgba(255, 100, 124, 0.35)' }
            ]
        });

        renderGauge('forecast-profile-risk-gauge', {
            title: t('forecast.profileRiskGaugeTitle'),
            value: riskState.score,
            min: 0,
            max: 100,
            decimals: 0,
            suffix: '%',
            barColor: riskState.level === 'high' ? '#ff647c' : riskState.level === 'medium' ? '#ffc857' : '#54f2c2',
            threshold: {
                line: { color: '#eef4ff', width: 2 },
                thickness: 0.8,
                value: riskState.level === 'high' ? 65 : riskState.level === 'medium' ? 30 : 15
            },
            steps: [
                { range: [0, 30], color: 'rgba(84, 242, 194, 0.30)' },
                { range: [30, 65], color: 'rgba(255, 200, 87, 0.30)' },
                { range: [65, 100], color: 'rgba(255, 100, 124, 0.35)' }
            ]
        });
    }

    if (flagsNode) {
        if (!flags.length) {
            flagsNode.innerHTML = `<div class="recommendation-box"><i class="bi bi-shield-check"></i> ${t('profileEffect.noFlags')}</div>`;
            return;
        }

        flagsNode.innerHTML = flags.map(flag => {
            const severity = getProfileFlagSeverity(flag);
            const icon = getRiskIconBySeverity(severity);
            return `<div class="recommendation-box profile-flag-${severity}"><i class="bi bi-${icon}"></i> ${localizeProfileRiskFlag(flag)}</div>`;
        }).join('');
    }
}

function renderProfileEffectRecommendations(profileEffect) {
    const flagsNode = document.getElementById('recommendations-profile-flags');
    const riskGaugeNode = document.getElementById('recommendations-profile-risk-gauge');
    const hasProfileData = profileEffect?.has_profile_data !== false;
    const flags = profileEffect?.risk_flags || [];
    const fallbackRisk = Number(profileEffect?.profile_risk_index);
    const riskState = buildProfileRiskState(flags, Number.isFinite(fallbackRisk) ? fallbackRisk : null);

    if (!hasProfileData) {
        if (riskGaugeNode) {
            riskGaugeNode.innerHTML = `<div class="recommendation-box"><i class="bi bi-info-circle"></i> ${currentLang === 'en' ? 'Profile data is not available yet.' : 'Дані профілю ще недоступні.'}</div>`;
        }
    } else {
        renderGauge('recommendations-profile-risk-gauge', {
            title: t('recommendations.profileRiskGaugeTitle'),
            value: riskState.score,
            min: 0,
            max: 100,
            decimals: 0,
            suffix: '%',
            barColor: riskState.level === 'high' ? '#ff647c' : riskState.level === 'medium' ? '#ffc857' : '#54f2c2',
            steps: [
                { range: [0, 30], color: 'rgba(84, 242, 194, 0.30)' },
                { range: [30, 65], color: 'rgba(255, 200, 87, 0.30)' },
                { range: [65, 100], color: 'rgba(255, 100, 124, 0.35)' }
            ]
        });
    }

    if (!flagsNode) return;

    if (!hasProfileData) {
        flagsNode.innerHTML = `<div class="recommendation-box"><i class="bi bi-info-circle"></i> ${currentLang === 'en' ? 'Profile data is not available yet.' : 'Дані профілю ще недоступні.'}</div>`;
        return;
    }

    if (!flags.length) {
        flagsNode.innerHTML = `<div class="recommendation-box"><i class="bi bi-shield-check"></i> ${t('profileEffect.noFlags')}</div>`;
        return;
    }

    flagsNode.innerHTML = flags.map(flag => {
        const severity = getProfileFlagSeverity(flag);
        const icon = getRiskIconBySeverity(severity);
        return `<div class="recommendation-box profile-flag-${severity}"><i class="bi bi-${icon}"></i> ${localizeProfileRiskFlag(flag)}</div>`;
    }).join('');
}

function renderIndicatorCoverage(coverage) {
    const container = document.getElementById('indicator-coverage');
    const note = document.getElementById('indicator-coverage-note');
    if (!container) return;

    const order = [
        {
            key: 'physiological',
            title: t('analysis.groupPhysiological'),
            icon: 'heart-pulse'
        },
        {
            key: 'activity',
            title: t('analysis.groupActivity'),
            icon: 'activity'
        },
        {
            key: 'recovery',
            title: t('analysis.groupRecovery'),
            icon: 'moon-stars'
        },
        {
            key: 'derived',
            title: t('analysis.groupDerived'),
            icon: 'cpu'
        }
    ];

    container.innerHTML = order.map(group => {
        const groupData = coverage?.[group.key] || { present: [], missing: [] };
        const present = groupData.present || [];
        const missing = groupData.missing || [];
        const total = present.length + missing.length;
        const presentHtml = present.map(field => `<span class="indicator-pill indicator-pill--present"><i class="bi bi-check2"></i>${getIndicatorLabel(field)}</span>`).join('');
        const missingHtml = missing.map(field => `<span class="indicator-pill indicator-pill--missing"><i class="bi bi-dash"></i>${getIndicatorLabel(field)}</span>`).join('');

        return `
            <div class="indicator-group">
                <div class="indicator-group-head">
                    <div class="indicator-group-title"><i class="bi bi-${group.icon}"></i>${group.title}</div>
                    <div class="indicator-group-meta">${present.length}/${total} ${t('analysis.coveragePresent')}</div>
                </div>
                <div class="indicator-pill-row">${presentHtml || `<span class="indicator-pill indicator-pill--missing">${t('analysis.coverageEmpty')}</span>`}</div>
                ${missing.length ? `<div class="indicator-note">${t('analysis.coverageMissing')}</div><div class="indicator-pill-row">${missingHtml}</div>` : ''}
            </div>
        `;
    }).join('');

    if (note && coverage) {
        const presentTotal = Object.values(coverage).reduce((sum, group) => sum + (group.present?.length || 0), 0);
        note.textContent = t('analysis.coverageNote', { count: presentTotal });
    }
}

function getCurrentDataColumns() {
    if (currentData?.columns?.length) {
        return currentData.columns;
    }

    if (currentData?.data?.length) {
        return Object.keys(currentData.data[0] || {});
    }

    return [];
}

function buildCoverageFromColumns(columns) {
    const columnSet = new Set(columns.map(column => column.toLowerCase()));

    const groups = {
        physiological: ['heart_rate', 'resting_heart_rate', 'max_heart_rate', 'hrv'],
        activity: ['steps', 'distance', 'duration', 'workout_count', 'calories', 'activity_type'],
        recovery: ['sleep', 'sleep_quality', 'sleep_rem', 'sleep_deep', 'recovery_score'],
        derived: ['training_load', 'intensity']
    };

    return Object.fromEntries(Object.entries(groups).map(([group, fields]) => {
        const present = fields.filter(field => columnSet.has(field));
        const missing = fields.filter(field => !columnSet.has(field));
        return [group, { present, missing }];
    }));
}

function renderCoveragePanel(containerId, noteId, coverage, titleKey) {
    const container = document.getElementById(containerId);
    const note = noteId ? document.getElementById(noteId) : null;
    if (!container) return;

    const groups = [
        { key: 'physiological', title: t('analysis.groupPhysiological'), icon: 'heart-pulse' },
        { key: 'activity', title: t('analysis.groupActivity'), icon: 'activity' },
        { key: 'recovery', title: t('analysis.groupRecovery'), icon: 'moon-stars' },
        { key: 'derived', title: t('analysis.groupDerived'), icon: 'cpu' }
    ];

    container.innerHTML = groups.map(group => {
        const groupData = coverage?.[group.key] || { present: [], missing: [] };
        const present = groupData.present || [];
        const missing = groupData.missing || [];
        return `
            <div class="indicator-group">
                <div class="indicator-group-head">
                    <div class="indicator-group-title"><i class="bi bi-${group.icon}"></i>${group.title}</div>
                    <div class="indicator-group-meta">${present.length}/${present.length + missing.length} ${t('analysis.coveragePresent')}</div>
                </div>
                <div class="indicator-pill-row">
                    ${present.map(field => `<span class="indicator-pill indicator-pill--present"><i class="bi bi-check2"></i>${getIndicatorLabel(field)}</span>`).join('') || `<span class="indicator-pill indicator-pill--missing">${t('analysis.coverageEmpty')}</span>`}
                </div>
            </div>
        `;
    }).join('');

    if (note) {
        note.textContent = t(titleKey);
    }
}

function renderForecastSupportPanel() {
    const minimumNode = document.getElementById('forecast-minimum-data');
    if (!minimumNode) return;

    const columns = getCurrentDataColumns();
    const coverage = buildCoverageFromColumns(columns);
    const hasHeartRate = columns.some(column => column.toLowerCase() === 'heart_rate');
    const hasDuration = columns.some(column => column.toLowerCase() === 'duration');
    const hasStepsOrDistance = columns.some(column => ['steps', 'distance'].includes(column.toLowerCase()));

    minimumNode.innerHTML = [
        {
            key: 'heart_rate',
            title: t('analysis.indicators.heartRate'),
            detail: t('forecast.requiredMetric'),
            required: true,
            ok: hasHeartRate
        },
        {
            key: 'duration',
            title: t('analysis.indicators.duration'),
            detail: t('forecast.requiredMetric'),
            required: true,
            ok: hasDuration
        },
        {
            key: 'steps_or_distance',
            title: t('forecast.stepsOrDistance'),
            detail: t('forecast.requiredMetric'),
            required: true,
            ok: hasStepsOrDistance
        },
        {
            key: 'sleep_hrv',
            title: t('forecast.advancedMetric'),
            detail: t('forecast.optionalMetric'),
            required: false,
            ok: columns.some(column => ['sleep', 'hrv', 'resting_heart_rate'].includes(column.toLowerCase()))
        }
    ].map(item => `
        <div class="requirement-chip ${item.required ? 'required' : 'optional'}">
            <strong>${item.title}</strong>
            <span>${item.detail}</span>
            <span>${item.ok ? t('forecast.available') : t('forecast.missing')}</span>
        </div>
    `).join('');

    renderCoveragePanel('forecast-coverage-mini', 'forecast-data-note', coverage, 'forecast.dataNote');
}

function renderRecommendationsSupportPanel() {
    const columns = getCurrentDataColumns();
    const coverage = currentAnalysis?.indicator_coverage || buildCoverageFromColumns(columns);
    renderCoveragePanel('recommendations-coverage-mini', 'recommendations-data-note', coverage, 'recommendations.coverageIntro');
}

function getTrendDirectionLabel(direction) {
    if (direction === 'up') return { label: t('analysis.trendUp'), icon: 'arrow-up-right', className: 'up' };
    if (direction === 'down') return { label: t('analysis.trendDown'), icon: 'arrow-down-right', className: 'down' };
    return { label: t('analysis.trendStable'), icon: 'dash-lg', className: 'stable' };
}

function renderRecoveryAndTrends(analysis) {
    const readiness = analysis.recovery?.readiness_score || 0;
    const readinessNode = document.getElementById('recovery-readiness');
    const badgeNode = document.getElementById('recovery-readiness-badge');
    const sleepNode = document.getElementById('recovery-sleep');
    const hrvNode = document.getElementById('recovery-hrv');
    const restingNode = document.getElementById('recovery-resting-hr');
    const trendNode = document.getElementById('trend-summary');

    if (readinessNode) {
        readinessNode.textContent = `${Math.round(readiness)}%`;
    }
    if (badgeNode) {
        let tone = t('analysis.recoveryLow');
        if (readiness >= 70) {
            tone = t('analysis.recoveryHigh');
        } else if (readiness >= 45) {
            tone = t('analysis.recoveryMid');
        }
        badgeNode.textContent = tone;
    }

    if (sleepNode) sleepNode.textContent = `${formatMetricValue(analysis.sleep?.avg_duration, ' h')} · ${formatMetricValue(analysis.sleep?.avg_quality, '%')}`;
    if (hrvNode) hrvNode.textContent = formatMetricValue(analysis.recovery?.hrv_avg, ' ms');
    if (restingNode) restingNode.textContent = formatMetricValue(analysis.recovery?.resting_hr_avg, ' bpm');

    if (trendNode) {
        const trendOrder = [
            { key: 'heart_rate', title: t('analysis.trendHeartRate'), suffix: ' bpm' },
            { key: 'duration', title: t('analysis.trendDuration'), suffix: ' min' },
            { key: 'steps', title: t('analysis.trendSteps'), suffix: '' },
            { key: 'training_load', title: t('analysis.trendLoad'), suffix: '' }
        ];

        trendNode.innerHTML = trendOrder.map(item => {
            const trend = analysis.trends?.[item.key] || {};
            const label = getTrendDirectionLabel(trend.direction);
            return `
                <div class="trend-tile">
                    <div class="trend-tile-head">
                        <strong>${item.title}</strong>
                        <span class="trend-direction ${label.className}"><i class="bi bi-${label.icon}"></i>${label.label}</span>
                    </div>
                    <div class="trend-detail">${t('analysis.avg3d')}: ${formatMetricValue(trend.avg_3d, item.suffix)} · ${t('analysis.avg7d')}: ${formatMetricValue(trend.avg_7d, item.suffix)}</div>
                </div>
            `;
        }).join('');
    }
}

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    // Set up navigation
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const page = this.getAttribute('data-page');
            changePage(page);
        });
    });

    // Check if system is ready
    document.body.setAttribute('data-page', 'home');
    initLocalization();
    initHeroSpotlightMotion();

    const supportInput = document.getElementById('support-chat-input');
    if (supportInput) {
        supportInput.addEventListener('keydown', (event) => {
            if (event.key === 'Enter' && !event.shiftKey) {
                event.preventDefault();
                sendSupportMessage();
            }
        });
    }

    window.checkSystemHealth?.();
    checkAuthState();
});

function initLocalization() {
    document.querySelectorAll('[data-lang-toggle]').forEach(button => {
        button.addEventListener('click', () => setLanguage(button.getAttribute('data-lang-toggle')));
    });

    // Ensure there is a localized custom file button even if the template still
    // contains the original native file input (covers cached/old templates).
    (function ensureCustomFileControl(){
        const fileInput = document.getElementById('fileInput');
        if (!fileInput) return;

        // Hide native input visually
        fileInput.classList.add('d-none');

        // Create wrapper elements if missing
        let fileButton = document.getElementById('fileButton');
        let fileNameNode = document.getElementById('fileName');
        if (!fileButton) {
            fileButton = document.createElement('button');
            fileButton.type = 'button';
            fileButton.id = 'fileButton';
            fileButton.className = 'btn btn-light';
            fileInput.parentNode.insertBefore(fileButton, fileInput.nextSibling);
        }
        if (!fileNameNode) {
            fileNameNode = document.createElement('small');
            fileNameNode.id = 'fileName';
            fileNameNode.className = 'form-text text-muted ms-2';
            if (fileButton.nextSibling) {
                fileButton.parentNode.insertBefore(fileNameNode, fileButton.nextSibling);
            } else {
                fileButton.parentNode.appendChild(fileNameNode);
            }
        }

        // Wire interactions
        fileButton.addEventListener('click', () => fileInput.click());
        fileInput.addEventListener('change', () => {
            fileNameNode.textContent = fileInput.files && fileInput.files.length ? fileInput.files[0].name : t('status.noFileSelected');
        });

        // Initialize text
        fileButton.textContent = t('import.fileLabel');
        if (!(fileNameNode.textContent && fileNameNode.textContent.trim())) fileNameNode.textContent = t('status.noFileSelected');
    })();

    applyLanguage();
}

// ===== AUTH =====

function setAuthUI(authenticated, user = null) {
    const authShell = document.getElementById('auth-shell');
    const appShell = document.getElementById('app-shell');
    const userLabel = document.getElementById('auth-user');
    const logoutBtn = document.getElementById('logoutBtn');
    const adminNavItem = document.getElementById('admin-nav-item');

    if (authenticated) {
        currentUser = user;
        authShell.classList.add('d-none');
        appShell.classList.remove('d-none');
        userLabel.textContent = user ? `${user.username} (${user.email})` : '';
        logoutBtn.classList.remove('d-none');
        if (adminNavItem) {
            adminNavItem.classList.toggle('d-none', user?.role !== 'admin');
        }
        if (user?.role === 'admin' && document.body.getAttribute('data-page') === 'admin') {
            loadAdminDashboard();
        }
    } else {
        currentUser = null;
        authShell.classList.remove('d-none');
        appShell.classList.add('d-none');
        userLabel.textContent = '';
        logoutBtn.classList.add('d-none');
        if (adminNavItem) {
            adminNavItem.classList.add('d-none');
        }
        currentData = null;
        currentAnalysis = null;
        currentForecast = null;
        supportChatHistory = [];
        supportChatInitialized = false;
    }
}

async function checkAuthState() {
    try {
        const response = await fetch(`${API_BASE}/auth/me`);
        const data = await response.json();
        if (data.authenticated) {
            currentUser = data.user;
            setAuthUI(true, data.user);
        } else {
            setAuthUI(false);
        }
    } catch (error) {
        console.error('Auth state check failed:', error);
        setAuthUI(false);
    }
}

async function loginUser() {
    const email = document.getElementById('loginEmail').value.trim();
    const password = document.getElementById('loginPassword').value;

    if (!email || !password) {
        showAuthStatus(t('status.enterEmailPassword'), 'danger');
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });
        const data = await response.json();
        if (data.success) {
            currentUser = data.user;
            setAuthUI(true, data.user);
            showStatus(t('status.loginSuccess'), 'success');
        } else {
            showAuthStatus(localizeServerMessage(data.error) || t('status.loginFailed'), 'danger');
        }
    } catch (error) {
            showAuthStatus(`${currentLang === 'en' ? 'Error' : 'Помилка'}: ${error.message}`, 'danger');
    }
}

async function registerUser() {
    const username = document.getElementById('registerUsername').value.trim();
    const email = document.getElementById('registerEmail').value.trim();
    const password = document.getElementById('registerPassword').value;

    if (!username || !email || !password) {
        showAuthStatus(t('status.fillAllRegistration'), 'danger');
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/auth/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, email, password })
        });
        const data = await response.json();
        if (data.success) {
            currentUser = data.user;
            setAuthUI(true, data.user);
            showStatus(t('status.registerSuccess'), 'success');
        } else {
            showAuthStatus(localizeServerMessage(data.error) || t('status.registerFailed'), 'danger');
        }
    } catch (error) {
            showAuthStatus(`${currentLang === 'en' ? 'Error' : 'Помилка'}: ${error.message}`, 'danger');
    }
}

async function logoutUser() {
    try {
        await fetch(`${API_BASE}/auth/logout`, { method: 'POST' });
    } finally {
        currentUser = null;
        setAuthUI(false);
    }
}

function showAuthStatus(message, type = 'info') {
    const statusDiv = document.getElementById('auth-status');
    statusDiv.innerHTML = `<div class="alert alert-${type}">${message}</div>`;
}

function isAuthenticated() {
    return Boolean(currentUser);
}

function showElementStatus(elementId, message, type = 'info') {
    const statusDiv = document.getElementById(elementId);
    if (statusDiv) {
        statusDiv.innerHTML = `<div class="alert alert-${type}">${message}</div>`;
    }
}

function formatOptionalNumber(value) {
    if (value === null || value === undefined || value === '') {
        return '';
    }
    return value;
}

function isAdminUser() {
    return Boolean(currentUser && currentUser.role === 'admin');
}

function calculateBMI(heightCm, weightKg) {
    const height = Number(heightCm);
    const weight = Number(weightKg);
    if (!height || !weight) return null;
    const meters = height / 100;
    return weight / (meters * meters);
}

function prefillWorkoutDate() {
    const workoutDate = document.getElementById('workoutDate');
    if (!workoutDate) return;

    const now = new Date();
    const offset = now.getTimezoneOffset() * 60000;
    workoutDate.value = new Date(now - offset).toISOString().slice(0, 16);
}

async function loadProfileData() {
    if (!isAuthenticated()) return;

    try {
        const response = await fetch(`${API_BASE}/profile`);
        const data = await response.json();

        if (!data.success || !data.user) return;

        currentUser = data.user;
        const roleLabel = document.getElementById('profile-role');
        const statusLabel = document.getElementById('profile-account-status');
        const adminAccessLabel = document.getElementById('profile-admin-access');

        const user = data.user;
        const profileFields = {
            profileUsername: user.username,
            profileEmail: user.email,
            profileAge: formatOptionalNumber(user.age),
            profileSex: user.sex || '',
            profileHeight: formatOptionalNumber(user.height_cm),
            profileWeight: formatOptionalNumber(user.weight_kg),
            profileBpSys: formatOptionalNumber(user.blood_pressure_systolic),
            profileBpDia: formatOptionalNumber(user.blood_pressure_diastolic),
            profileRestHr: formatOptionalNumber(user.resting_heart_rate),
            profileHrv: formatOptionalNumber(user.hrv_baseline)
        };

        Object.entries(profileFields).forEach(([fieldId, value]) => {
            const field = document.getElementById(fieldId);
            if (field) field.value = value ?? '';
        });

        const bmi = calculateBMI(user.height_cm, user.weight_kg);
        setText('#profile-bmi', bmi ? bmi.toFixed(1) : '-');
        setText('#profile-bp', user.blood_pressure_systolic && user.blood_pressure_diastolic
            ? `${user.blood_pressure_systolic}/${user.blood_pressure_diastolic}`
            : '-');
        setText('#profile-resting-hr', user.resting_heart_rate ? `${Number(user.resting_heart_rate).toFixed(0)} bpm` : '-');
        if (roleLabel) roleLabel.textContent = user.role || 'user';
        if (statusLabel) statusLabel.textContent = user.is_active ? (currentLang === 'en' ? 'active' : 'активний') : (currentLang === 'en' ? 'blocked' : 'заблокований');
        if (adminAccessLabel) adminAccessLabel.textContent = user.role === 'admin' ? (currentLang === 'en' ? 'full' : 'повний') : '-';
    } catch (error) {
        console.error('Profile load failed:', error);
    }
}

function buildProfilePayload() {
    return {
        username: document.getElementById('profileUsername')?.value.trim(),
        email: document.getElementById('profileEmail')?.value.trim(),
        age: document.getElementById('profileAge')?.value,
        sex: document.getElementById('profileSex')?.value,
        height_cm: document.getElementById('profileHeight')?.value,
        weight_kg: document.getElementById('profileWeight')?.value,
        blood_pressure_systolic: document.getElementById('profileBpSys')?.value,
        blood_pressure_diastolic: document.getElementById('profileBpDia')?.value,
        resting_heart_rate: document.getElementById('profileRestHr')?.value,
        hrv_baseline: document.getElementById('profileHrv')?.value
    };
}

async function saveProfile() {
    if (!isAuthenticated()) {
        showElementStatus('profile-status', t('status.requireLogin'), 'warning');
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/profile`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(buildProfilePayload())
        });

        const data = await response.json();

        if (data.success && data.user) {
            currentUser = data.user;
            setAuthUI(true, data.user);
            showElementStatus('profile-status', t('profile.saved'), 'success');
            loadProfileData();
        } else {
            showElementStatus('profile-status', localizeServerMessage(data.error) || t('profile.saveFailed'), 'danger');
        }
    } catch (error) {
        showElementStatus('profile-status', `${currentLang === 'en' ? 'Error' : 'Помилка'}: ${error.message}`, 'danger');
    }
}

function formatAdminDate(value) {
    if (!value) return '-';
    const parsed = new Date(value);
    if (Number.isNaN(parsed.getTime())) return String(value);
    return parsed.toLocaleString(getLocaleCode());
}

function updateAdminSummary(users) {
    const totalUsers = users.length;
    const totalAdmins = users.filter(user => user.role === 'admin').length;
    const totalActive = users.filter(user => Boolean(Number(user.is_active ?? 1))).length;
    const totalBlocked = totalUsers - totalActive;

    setText('#admin-total-users', String(totalUsers));
    setText('#admin-total-admins', String(totalAdmins));
    setText('#admin-total-active', String(totalActive));
    setText('#admin-total-blocked', String(totalBlocked));
}

function renderAdminUsers(users) {
    const tableBody = document.getElementById('admin-users-table');
    if (!tableBody) return;

    if (!users.length) {
        tableBody.innerHTML = '<tr><td colspan="5" class="text-center text-secondary">Немає користувачів</td></tr>';
        updateAdminSummary(users);
        return;
    }

    tableBody.innerHTML = users.map(user => `
        <tr>
            <td>
                <input class="form-control form-control-sm mb-2" id="admin-username-${user.id}" value="${escapeHtml(user.username || '')}">
                <small class="text-secondary">ID: ${user.id}</small>
            </td>
            <td>
                <input class="form-control form-control-sm" id="admin-email-${user.id}" type="email" value="${escapeHtml(user.email || '')}">
            </td>
            <td>
                <select class="form-select form-select-sm" id="admin-role-${user.id}">
                    <option value="user" ${user.role === 'user' ? 'selected' : ''}>user</option>
                    <option value="admin" ${user.role === 'admin' ? 'selected' : ''}>admin</option>
                </select>
            </td>
            <td>
                <select class="form-select form-select-sm" id="admin-active-${user.id}">
                    <option value="1" ${Boolean(Number(user.is_active ?? 1)) ? 'selected' : ''}>active</option>
                    <option value="0" ${!Boolean(Number(user.is_active ?? 1)) ? 'selected' : ''}>blocked</option>
                </select>
            </td>
            <td>
                <div class="d-flex flex-column gap-2">
                    <button class="btn btn-sm btn-primary" onclick="saveAdminUser(${user.id})">Зберегти</button>
                    <button class="btn btn-sm ${Boolean(Number(user.is_active ?? 1)) ? 'btn-warning' : 'btn-success'}" onclick="toggleAdminUserActive(${user.id}, ${Boolean(Number(user.is_active ?? 1))})">
                        ${Boolean(Number(user.is_active ?? 1))
                            ? (currentLang === 'en' ? 'Block' : 'Заблокувати')
                            : (currentLang === 'en' ? 'Unblock' : 'Розблокувати')}
                    </button>
                    <button class="btn btn-sm btn-outline-danger" onclick="deleteAdminUser(${user.id})">Видалити</button>
                </div>
            </td>
        </tr>
    `).join('');

    updateAdminSummary(users);
}

function renderAdminActivity(logs) {
    const tableBody = document.getElementById('admin-activity-table');
    if (!tableBody) return;

    if (!logs.length) {
        tableBody.innerHTML = '<tr><td colspan="5" class="text-center text-secondary">Немає подій</td></tr>';
        return;
    }

    tableBody.innerHTML = logs.map(entry => `
        <tr>
            <td>${formatAdminDate(entry.created_at)}</td>
            <td>${escapeHtml(entry.action || '-')}</td>
            <td>${escapeHtml(entry.actor_username || entry.actor_user_id || '-')}</td>
            <td>${escapeHtml(entry.target_username || entry.target_user_id || '-')}</td>
            <td><small>${escapeHtml(entry.details || '-')}</small></td>
        </tr>
    `).join('');
}

async function loadAdminDashboard() {
    if (!isAdminUser()) return;

    try {
        const [usersResponse, activityResponse] = await Promise.all([
            fetch(`${API_BASE}/admin/users`),
            fetch(`${API_BASE}/admin/activity?limit=50`)
        ]);

        const usersData = await usersResponse.json();
        const activityData = await activityResponse.json();

        if (!usersData.success || !activityData.success) {
            showElementStatus('admin-status', currentLang === 'en' ? 'Failed to load admin data' : 'Не вдалося завантажити адмін-дані', 'danger');
            return;
        }

        renderAdminUsers(usersData.users || []);
        renderAdminActivity(activityData.logs || []);
        showElementStatus('admin-status', currentLang === 'en' ? 'Admin dashboard updated' : 'Адмін-панель оновлено', 'success');
    } catch (error) {
        showElementStatus('admin-status', `${currentLang === 'en' ? 'Error' : 'Помилка'}: ${error.message}`, 'danger');
    }
}

async function loadAdminActivity() {
    if (!isAdminUser()) return;

    try {
        const response = await fetch(`${API_BASE}/admin/activity?limit=50`);
        const data = await response.json();
        if (data.success) {
            renderAdminActivity(data.logs || []);
            showElementStatus('admin-status', currentLang === 'en' ? 'Activity refreshed' : 'Активність оновлено', 'success');
        } else {
            showElementStatus('admin-status', localizeServerMessage(data.error) || 'Failed to load activity', 'danger');
        }
    } catch (error) {
        showElementStatus('admin-status', `${currentLang === 'en' ? 'Error' : 'Помилка'}: ${error.message}`, 'danger');
    }
}

async function saveAdminUser(userId) {
    if (!isAdminUser()) return;

    const payload = {
        username: document.getElementById(`admin-username-${userId}`)?.value.trim(),
        email: document.getElementById(`admin-email-${userId}`)?.value.trim(),
        role: document.getElementById(`admin-role-${userId}`)?.value,
        is_active: document.getElementById(`admin-active-${userId}`)?.value === '1',
    };

    try {
        const response = await fetch(`${API_BASE}/admin/users/${userId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const data = await response.json();

        if (data.success) {
            if (Number(userId) === Number(currentUser?.id)) {
                currentUser = data.user;
                setAuthUI(true, data.user);
            }
            showElementStatus('admin-status', currentLang === 'en' ? 'User updated' : 'Користувача оновлено', 'success');
            loadAdminDashboard();
        } else {
            showElementStatus('admin-status', localizeServerMessage(data.error) || 'Failed to update user', 'danger');
        }
    } catch (error) {
        showElementStatus('admin-status', `${currentLang === 'en' ? 'Error' : 'Помилка'}: ${error.message}`, 'danger');
    }
}

async function deleteAdminUser(userId) {
    if (!isAdminUser()) return;

    const confirmed = window.confirm(currentLang === 'en'
        ? 'Delete this user and their data?'
        : 'Видалити цього користувача та його дані?');

    if (!confirmed) return;

    try {
        const response = await fetch(`${API_BASE}/admin/users/${userId}`, { method: 'DELETE' });
        const data = await response.json();

        if (data.success) {
            showElementStatus('admin-status', currentLang === 'en' ? 'User deleted' : 'Користувача видалено', 'success');
            loadAdminDashboard();
        } else {
            showElementStatus('admin-status', localizeServerMessage(data.error) || 'Failed to delete user', 'danger');
        }
    } catch (error) {
        showElementStatus('admin-status', `${currentLang === 'en' ? 'Error' : 'Помилка'}: ${error.message}`, 'danger');
    }
}

async function toggleAdminUserActive(userId, isActive) {
    if (!isAdminUser()) return;

    const endpoint = isActive ? 'block' : 'unblock';
    const confirmMessage = isActive
        ? (currentLang === 'en' ? 'Block this user account?' : 'Заблокувати цього користувача?')
        : (currentLang === 'en' ? 'Unblock this user account?' : 'Розблокувати цього користувача?');

    const confirmed = window.confirm(confirmMessage);
    if (!confirmed) return;

    try {
        const response = await fetch(`${API_BASE}/admin/users/${userId}/${endpoint}`, { method: 'POST' });
        const data = await response.json();

        if (data.success) {
            showElementStatus('admin-status', isActive
                ? (currentLang === 'en' ? 'User blocked' : 'Користувача заблоковано')
                : (currentLang === 'en' ? 'User unblocked' : 'Користувача розблоковано'), 'success');
            if (Number(userId) === Number(currentUser?.id)) {
                currentUser = data.user;
                setAuthUI(true, data.user);
            }
            loadAdminDashboard();
        } else {
            showElementStatus('admin-status', localizeServerMessage(data.error) || 'Failed to update user status', 'danger');
        }
    } catch (error) {
        showElementStatus('admin-status', `${currentLang === 'en' ? 'Error' : 'Помилка'}: ${error.message}`, 'danger');
    }
}

function buildWorkoutPayload() {
    return {
        workout_name: document.getElementById('workoutName')?.value.trim(),
        activity_type: document.getElementById('workoutType')?.value,
        date: document.getElementById('workoutDate')?.value,
        intensity: document.getElementById('workoutIntensity')?.value,
        heart_rate: document.getElementById('workoutHr')?.value,
        duration: document.getElementById('workoutDuration')?.value,
        steps: document.getElementById('workoutSteps')?.value,
        distance: document.getElementById('workoutDistance')?.value,
        calories: document.getElementById('workoutCalories')?.value,
        notes: document.getElementById('workoutNotes')?.value
    };
}

function mergeWorkoutIntoCurrentData(row, columns) {
    if (!currentData) {
        currentData = {
            success: true,
            records: 1,
            columns,
            preview: [row],
            data: [row]
        };
        return;
    }

    currentData.data = [row, ...(currentData.data || [])];
    currentData.preview = [row, ...((currentData.preview || []).slice(0, 4))];
    currentData.records = (currentData.records || currentData.data.length || 0) + 1;
    currentData.columns = Array.from(new Set([...(currentData.columns || []), ...columns]));
}

async function addWorkout() {
    if (!isAuthenticated()) {
        showElementStatus('workout-status', t('status.requireLogin'), 'warning');
        return;
    }

    const payload = buildWorkoutPayload();
    if (!payload.date || !payload.heart_rate || !payload.duration) {
        showElementStatus('workout-status', t('workout.missingFields'), 'danger');
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/workouts`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (data.success && data.data?.length) {
            const row = data.data[0];
            mergeWorkoutIntoCurrentData(row, data.columns || Object.keys(row));
            showElementStatus('workout-status', t('workout.saved'), 'success');
            updateHomeStats();
            if (document.getElementById('analysis')?.classList.contains('active')) {
                loadAnalysis();
            } else if (currentAnalysis) {
                loadAnalysis();
            }
            renderForecastSupportPanel();
            renderRecommendationsSupportPanel();
        } else {
            showElementStatus('workout-status', localizeServerMessage(data.error) || t('workout.saveFailed'), 'danger');
        }
    } catch (error) {
        showElementStatus('workout-status', `${currentLang === 'en' ? 'Error' : 'Помилка'}: ${error.message}`, 'danger');
    }
}

// Change Page
function changePage(pageName) {
    if (!isAuthenticated()) {
        setAuthUI(false);
        return;
    }

    if (pageName === 'admin' && !isAdminUser()) {
        showStatus(currentLang === 'en' ? 'Admin access required' : 'Потрібен доступ адміністратора', 'warning');
        return;
    }

    // Hide all pages
    document.querySelectorAll('.page').forEach(page => {
        page.classList.remove('active');
    });

    // Show selected page
    const page = document.getElementById(pageName);
    if (page) {
        page.classList.add('active');
        document.body.setAttribute('data-page', pageName);

        // Update active nav link
        document.querySelectorAll('.nav-link').forEach(link => {
            link.classList.remove('active');
            if (link.getAttribute('data-page') === pageName) {
                link.classList.add('active');
            }
        });

        // Load page data
        if (pageName === 'analysis' && currentData) {
            loadAnalysis();
        } else if (pageName === 'profile') {
            loadProfileData();
            prefillWorkoutDate();
        } else if (pageName === 'admin') {
            loadAdminDashboard();
        } else if (pageName === 'recommendations' && currentData) {
            loadRecommendations();
            renderRecommendationsSupportPanel();
        } else if (pageName === 'forecast' && currentForecast) {
            renderForecastResults(currentForecast);
            renderForecastSupportPanel();
        } else if (pageName === 'forecast' && currentData) {
            renderForecastSupportPanel();
        } else if (pageName === 'support') {
            initSupportChat();
        }

        // On small screens close the expanded navbar after navigation.
        const navCollapse = document.getElementById('navbarNav');
        if (window.innerWidth < 992 && navCollapse?.classList.contains('show') && window.bootstrap?.Collapse) {
            window.bootstrap.Collapse.getOrCreateInstance(navCollapse).hide();
        }
    }
}

// Check System Health
async function checkSystemHealth() {
    try {
        const response = await fetch(`${API_BASE}/health`);
        const data = await response.json();
        console.log('System Health:', data);
    } catch (error) {
        console.error('System health check failed:', error);
    }
}

// ===== FILE UPLOAD =====

async function uploadFile() {
    if (!isAuthenticated()) {
        showStatus(t('status.requireLogin'), 'warning');
        return;
    }

    const fileInput = document.getElementById('fileInput');
    const file = fileInput.files[0];

    if (!file) {
        showStatus(t('status.uploadNoFile'), 'danger');
        return;
    }

    const formData = new FormData();
    formData.append('file', file, file.name || 'upload.csv');

    showStatus(t('status.uploadStart'), 'info');

    try {
        const response = await fetch(`${API_BASE}/upload`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (data.success || data.records) {
            currentData = data;
            showStatus(t('status.uploadSuccess', { count: data.records || data.preview?.length || 0 }), 'success');

            // Always move to import page so the preview is visible right after upload.
            changePage('import');
            showPreview(data);
            updateHomeStats();

            // Auto-load analysis
            setTimeout(() => loadAnalysis(), 500);
        } else {
            showStatus(`❌ ${localizeServerMessage(data.error)}`, 'danger');
        }
    } catch (error) {
            showStatus(`${currentLang === 'en' ? 'Error' : 'Помилка'}: ${error.message}`, 'danger');
        console.error('Upload error:', error);
    }
}

// Load Sample Data
async function loadSampleData() {
    if (!isAuthenticated()) {
        showStatus(t('status.requireLogin'), 'warning');
        return;
    }

    showStatus(t('status.sampleStart'), 'info');

    try {
        const response = await fetch(`${API_BASE}/load-sample`);
        const data = await response.json();

        if (data.success) {
            currentData = data;
            showStatus(t('status.sampleSuccess', { count: data.records || data.preview?.length || 0 }), 'success');

            // Demo can be triggered from home; redirect to import so users can see the table.
            changePage('import');
            showPreview(data);
            updateHomeStats();

            // Show home stats if on home page
            const statsSection = document.getElementById('home-stats');
            if (statsSection) {
                statsSection.classList.remove('d-none');
            }

            // Auto-switch to analysis
            setTimeout(() => loadAnalysis(), 500);
        } else {
            showStatus(`❌ ${localizeServerMessage(data.error)}`, 'danger');
        }
    } catch (error) {
            showStatus(`${currentLang === 'en' ? 'Error' : 'Помилка'}: ${error.message}`, 'danger');
        console.error('Sample data error:', error);
    }
}

// Show Status Message
function showStatus(message, type = 'info') {
    const statusDiv = document.getElementById('status') || document.getElementById('forecast-status') || document.getElementById('auth-status');
    if (statusDiv) {
        statusDiv.innerHTML = `<div class="alert alert-${type}">${message}</div>`;
        setTimeout(() => {
            statusDiv.innerHTML = '';
        }, 5000);
    }
}

function escapeHtml(value) {
    return String(value)
        .replaceAll('&', '&amp;')
        .replaceAll('<', '&lt;')
        .replaceAll('>', '&gt;')
        .replaceAll('"', '&quot;')
        .replaceAll("'", '&#39;');
}

function formatPreviewDate(value) {
    if (value === null || value === undefined) return '-';

    const text = String(value).trim();
    if (!text) return '-';

    const isoPrefixMatch = text.match(/^(\d{4}-\d{2}-\d{2})/);
    if (isoPrefixMatch) {
        return isoPrefixMatch[1];
    }

    const parsedMs = Date.parse(text);
    if (!Number.isNaN(parsedMs)) {
        const date = new Date(parsedMs);
        const year = date.getUTCFullYear();
        const month = String(date.getUTCMonth() + 1).padStart(2, '0');
        const day = String(date.getUTCDate()).padStart(2, '0');
        return `${year}-${month}-${day}`;
    }

    return text;
}

function formatPreviewNumber(value, columnName) {
    const numberValue = Number(value);
    if (Number.isNaN(numberValue)) return value;

    const integerColumns = new Set(['heart_rate', 'duration', 'steps', 'calories', 'workout_count', 'resting_heart_rate', 'max_heart_rate']);
    if (integerColumns.has(columnName)) {
        return Math.round(numberValue).toLocaleString(getLocaleCode());
    }

    if (Math.abs(numberValue - Math.round(numberValue)) < 0.0001) {
        return Math.round(numberValue).toLocaleString(getLocaleCode());
    }

    return numberValue.toLocaleString(getLocaleCode(), {
        minimumFractionDigits: 0,
        maximumFractionDigits: 2
    });
}

function formatPreviewCell(value, columnName) {
    if (value === null || value === undefined || value === '') return '-';

    if (columnName === 'date') {
        return formatPreviewDate(value);
    }

    if (typeof value === 'number' || (typeof value === 'string' && value.trim() !== '' && !Number.isNaN(Number(value)))) {
        return formatPreviewNumber(value, columnName);
    }

    return String(value);
}

function getPreviewRows(data) {
    if (Array.isArray(data?.preview) && data.preview.length > 0) {
        return data.preview;
    }

    if (Array.isArray(data?.data) && data.data.length > 0) {
        return data.data.slice(0, 5);
    }

    return [];
}

function focusPreviewSection() {
    const previewSection = document.getElementById('preview-section');
    if (!previewSection) return;

    requestAnimationFrame(() => {
        previewSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
}

// Show Data Preview
function showPreview(data) {
    const previewSection = document.getElementById('preview-section');
    const table = document.getElementById('previewTable');
    const previewRows = getPreviewRows(data);

    if (!previewSection || !table || previewRows.length === 0) return;

    // Create header
    const thead = table.querySelector('thead');
    const columnNames = data.columns || Object.keys(previewRows[0] || {});
    thead.innerHTML = `<tr>${columnNames.map(col => `<th>${col}</th>`).join('')}</tr>`;

    // Create rows
    const tbody = table.querySelector('tbody');
    tbody.innerHTML = previewRows.map(row => {
        return `<tr>${columnNames.map(col => {
            const value = row[col];
            const formatted = formatPreviewCell(value, col);
            return `<td>${escapeHtml(formatted)}</td>`;
        }).join('')}</tr>`;
    }).join('');

    previewSection.classList.remove('d-none');

    if (document.getElementById('import')?.classList.contains('active')) {
        focusPreviewSection();
    }
}

// Update Home Stats
function updateHomeStats() {
    if (!currentData) return;

    loadAnalysisData().then(analysis => {
        if (analysis && analysis.analysis) {
            const stats = analysis.analysis;
            animateValue('stat-sessions', stats.sessions || 0);
            animateValue('stat-avg-hr', Math.round(stats.heart_rate?.avg || 0), { suffix: ' bpm' });
            animateValue('stat-duration', Math.round(stats.total_duration || 0), { suffix: ' min' });
            animateValue('stat-steps', stats.steps?.total || 0);
            renderHomeSpotlight(stats);
        }
    });
}

function renderHomeSpotlight(analysis) {
    if (!analysis) return;

    const readiness = Math.round(analysis.recovery?.readiness_score || 0);
    const sleepHours = analysis.sleep?.avg_duration;
    const sleepQuality = analysis.sleep?.avg_quality;
    const activityScore = Math.round(Math.min(100, ((analysis.steps?.total || 0) / 150) + ((analysis.training_load || 0) * 1.5)));
    const stressIndex = Math.round(Math.max(0, Math.min(100, (100 - readiness) + ((analysis.recovery?.resting_hr_avg || 0) / 2.8))));
    const trainingLoad = Math.round(analysis.training_load || 0);
    const cycleDay = analysis.cycle?.day || analysis.recovery?.cycle_day || 6;
    const readinessLabel = readiness >= 70 ? t('hero.readinessReady') : readiness >= 45 ? t('hero.readinessCaution') : t('hero.readinessRecover');
    const readinessCopy = readiness >= 70 ? t('hero.copyReady') : readiness >= 45 ? t('hero.copyCaution') : t('hero.copyRecover');
    const readinessNote = readiness >= 70
        ? t('hero.noteReady')
        : readiness >= 45
            ? t('hero.noteCaution')
            : t('hero.noteRecover');

    const updateText = (id, value) => {
        const node = document.getElementById(id);
        if (node && value !== undefined && value !== null) node.textContent = value;
    };

    updateText('hero-readiness-mini', readiness || '-');
    updateText('hero-sleep-mini', sleepHours ? `${Number(sleepHours).toFixed(1)}${t('hero.hourUnit')}` : (sleepQuality ? `${Math.round(sleepQuality)}%` : '-'));
    updateText('hero-activity-mini', activityScore || 0);
    updateText('hero-cycle-mini', cycleDay);
    updateText('hero-readiness-score', readiness || '-');
    updateText('hero-readiness-label', readinessLabel);
    updateText('hero-readiness-copy', readinessCopy);
    updateText('hero-readiness-note', readinessNote);
    updateText('hero-bottom-metric-title', t('hero.bottomSleep'));
    updateText('hero-bottom-metric-value', sleepHours ? `${Number(sleepHours).toFixed(1)}${t('hero.hourUnit')} · ${sleepQuality ? Math.round(sleepQuality) + '%' : '—'}` : t('hero.bottomNoData'));
    updateText('hero-tab-left', t('hero.tabTrainingLoad', { value: trainingLoad }));
    updateText('hero-tab-right', t('hero.tabStressIndex', { value: stressIndex }));

    const shell = document.querySelector('.hero-spotlight-shell');
    if (shell) {
        shell.classList.remove('state-high', 'state-mid', 'state-low');
        shell.classList.add(readiness >= 70 ? 'state-high' : readiness >= 45 ? 'state-mid' : 'state-low');
    }

    animateHeroReadinessArc(readiness);
}

// ===== ANALYSIS =====

async function loadAnalysisData() {
    if (!isAuthenticated()) {
        return null;
    }

    try {
        const response = await fetch(`${API_BASE}/analysis`);
        return await response.json();
    } catch (error) {
        console.error('Analysis error:', error);
        return null;
    }
}

async function loadAnalysis() {
    if (!currentData) {
        changePage('import');
        return;
    }

    const analysis = await loadAnalysisData();
    if (!analysis) {
        showStatus(currentLang === 'en' ? 'Analysis request failed' : 'Запит аналізу не вдався', 'danger');
        return;
    }

    if (!analysis.success || !analysis.analysis) {
        showStatus(localizeServerMessage(analysis.error || 'No data loaded'), 'warning');
        return;
    }

    primeChartLoading(['chart-hr', 'chart-duration', 'chart-steps', 'chart-intensity']);

    currentAnalysis = analysis.analysis;

    // Update summary cards
    animateValue('analysis-sessions', currentAnalysis.sessions || 0);
    animateValue('analysis-avg-hr', Math.round(currentAnalysis.heart_rate.avg), { suffix: ' bpm' });
    animateValue('analysis-duration', Math.round(currentAnalysis.total_duration), { suffix: ' min' });
    animateValue('analysis-load', Math.round(currentAnalysis.training_load));

    const insights = buildAnalysisInsights(currentAnalysis);
    const riskNode = document.getElementById('insight-risk');
    const focusNode = document.getElementById('insight-focus');
    const trendNode = document.getElementById('insight-trend');

    if (riskNode) riskNode.textContent = insights.riskText;
    if (focusNode) focusNode.textContent = insights.focusText;
    if (trendNode) trendNode.textContent = insights.trendText;
    setInsightTone(insights.riskLevel);

    renderIndicatorCoverage(currentAnalysis.indicator_coverage);
    renderRecoveryAndTrends(currentAnalysis);
    renderHomeSpotlight(currentAnalysis);

    // Load charts
    loadCharts();
}

async function loadCharts() {
    if (!currentData) return;

    // Heart Rate Chart
    try {
        const hrData = currentData.data?.map((d, i) => ({
            date: d.date,
            value: d.heart_rate
        })) || [];

        if (hrData.length > 0) {
            const trace = {
                type: 'scatter',
                mode: 'lines+markers',
                x: hrData.map(d => d.date),
                y: hrData.map(d => d.value),
                name: t('analysis.chartHr'),
                line: { color: '#35a7ff', width: 2.4, shape: 'spline' },
                marker: { size: 4, color: '#54f2c2' }
            };

            renderPlot('chart-hr', [trace], getPlotLayout(t('analysis.chartHr'), t('analysis.date'), t('analysis.hrAxis')));
        }
    } catch (e) {
        console.error('HR chart error:', e);
    }

    // Duration Chart
    try {
        const dailyData = currentData.data?.reduce((acc, d) => {
            const date = d.date?.split(' ')[0] || d.date;
            const existing = acc.find(item => item.date === date);
            if (existing) {
                existing.duration += d.duration || 0;
            } else {
                acc.push({ date, duration: d.duration || 0 });
            }
            return acc;
        }, []) || [];

        if (dailyData.length > 0) {
            const trace = {
                type: 'bar',
                x: dailyData.map(d => d.date),
                y: dailyData.map(d => d.duration),
                marker: { color: '#35a7ff' }
            };

            renderPlot('chart-duration', [trace], getPlotLayout(t('analysis.chartDuration'), t('analysis.date'), t('analysis.minutes')));
        }
    } catch (e) {
        console.error('Duration chart error:', e);
    }

    // Steps Chart
    try {
        const stepsData = currentData.data?.map(d => ({
            date: d.date?.split(' ')[0] || d.date,
            steps: d.steps || 0
        })) || [];

        if (stepsData.length > 0) {
            const trace = {
                type: 'bar',
                x: stepsData.map(d => d.date),
                y: stepsData.map(d => d.steps),
                marker: { color: '#54f2c2' }
            };

            renderPlot('chart-steps', [trace], getPlotLayout(t('analysis.chartSteps'), t('analysis.date'), t('analysis.stepsAxis')));
        }
    } catch (e) {
        console.error('Steps chart error:', e);
    }

    // Intensity Chart
    if (currentAnalysis && currentAnalysis.intensity_distribution) {
        const intensity = currentAnalysis.intensity_distribution;
        const intensityContainer = document.getElementById('chart-intensity');
        if (intensityContainer) {
            intensityContainer.classList.add('intensity-donut-modern');
        }

        const intensityItems = [
            { label: t('analysis.intensityLow'), value: intensity.low || 0, color: '#31d6a2' },
            { label: t('analysis.intensityMedium'), value: intensity.medium || 0, color: '#ffd166' },
            { label: t('analysis.intensityHigh'), value: intensity.high || 0, color: '#ff6f91' }
        ].filter(item => item.value > 0);

        const chartData = intensityItems.length ? intensityItems : [
            { label: t('analysis.intensityLow'), value: 1, color: '#31d6a2' }
        ];
        const totalSessions = chartData.reduce((sum, item) => sum + item.value, 0);
        const dominantItem = chartData.reduce((max, item) => (item.value > max.value ? item : max), chartData[0]);
        const dominantLabel = dominantItem.label;
        const dominantShare = totalSessions > 0 ? (dominantItem.value / totalSessions) * 100 : 0;

        const trace = {
            type: 'pie',
            labels: chartData.map(item => item.label),
            values: chartData.map(item => item.value),
            hole: 0.7,
            sort: false,
            direction: 'clockwise',
            rotation: 118,
            pull: chartData.map(item => item.label === dominantLabel ? 0.045 : 0),
            marker: {
                colors: chartData.map(item => item.color),
                line: {
                    color: 'rgba(13, 21, 34, 0.92)',
                    width: 3
                }
            },
            texttemplate: '%{label}<br><b>%{percent}</b>',
            textposition: 'outside',
            textfont: {
                color: '#d9e7ff',
                size: 12
            },
            automargin: true,
            hovertemplate: `%{label}<br>${currentLang === 'en' ? 'Sessions' : 'Сесії'}: <b>%{value}</b><br>${currentLang === 'en' ? 'Share' : 'Частка'}: <b>%{percent}</b><extra></extra>`,
            hoverlabel: {
                bgcolor: 'rgba(9, 16, 27, 0.96)',
                bordercolor: 'rgba(159, 177, 202, 0.42)',
                font: { color: '#eef4ff', size: 12 }
            }
        };

        renderPlot('chart-intensity', [trace], {
            ...PLOT_LAYOUT_BASE,
            title: {
                text: t('analysis.chartIntensity'),
                x: 0.03,
                xanchor: 'left'
            },
            showlegend: false,
            legend: {
                orientation: 'h',
                x: 0.5,
                xanchor: 'center',
                y: -0.06,
                font: { color: '#d7e4fb', size: 12 }
            },
            annotations: [
                {
                    text: `<b>${dominantShare.toFixed(0)}%</b><br><span style="font-size:11px;color:#9bb3d8">${dominantLabel}</span><br><span style="font-size:10px;color:#7f96ba">${currentLang === 'en' ? `${totalSessions} sessions` : `${totalSessions} сесій`}</span>`,
                    x: 0.5,
                    y: 0.5,
                    xref: 'paper',
                    yref: 'paper',
                    showarrow: false,
                    align: 'center',
                    font: { size: 20, color: '#eef4ff' }
                }
            ],
            margin: { t: 56, r: 56, b: 56, l: 56 }
        });
    }
}

function renderForecastResults(data) {
    currentForecast = data;

    const resultsDiv = document.getElementById('forecast-results');
    const emptyForecast = document.getElementById('forecast-empty');
    if (emptyForecast) {
        emptyForecast.classList.add('d-none');
    }

    const predictedLoad = Math.round(data.next_load.predicted_load);
    animateValue('forecast-load', predictedLoad);
    document.getElementById('forecast-category').textContent = localizeLoadCategory(data.next_load.load_category);
    animateValue('forecast-r2', data.r_squared * 100, { suffix: '%', decimals: 1 });

    const scenarioBase = predictedLoad;
    animateValue('scenario-conservative', Math.round(scenarioBase * 0.88));
    animateValue('scenario-baseline', scenarioBase);
    animateValue('scenario-aggressive', Math.round(scenarioBase * 1.12));

    renderForecastOutlook(data.outlook || null, data.forecasts || []);

    resultsDiv.classList.remove('d-none');
    renderProfileEffectForecast(data.profile_effect || null);

    const forecasts = data.forecasts || [];
    const trace = {
        type: 'scatter',
        mode: 'lines+markers',
        x: forecasts.map(f => `${t('forecast.day')} ${f.day}`),
        y: forecasts.map(f => f.predicted_load),
        name: t('forecast.chartTitle'),
        line: { color: '#35a7ff', width: 2.4, shape: 'spline' },
        marker: { size: 6, color: '#54f2c2' }
    };

    renderPlot('chart-forecast', [trace], getPlotLayout(t('forecast.chartTitle'), t('forecast.day'), t('forecast.load')));
}

function renderForecastOutlook(outlook, forecasts = []) {
    const healthNode = document.getElementById('forecast-health-status');
    const trainingNode = document.getElementById('forecast-training-status');
    const changeNode = document.getElementById('forecast-load-change');
    const overloadNode = document.getElementById('forecast-overload-risk');
    const hrNode = document.getElementById('forecast-hr-status');
    const caloriesNode = document.getElementById('forecast-calories-status');
    const weightNode = document.getElementById('forecast-weight-status');
    const mealsNode = document.getElementById('forecast-meals-status');
    const summaryNode = document.getElementById('forecast-next-text');
    const actionsNode = document.getElementById('forecast-next-actions');

    if (!outlook || !outlook.health || !outlook.training) {
        if (healthNode) healthNode.textContent = '-';
        if (trainingNode) trainingNode.textContent = '-';
        if (changeNode) changeNode.textContent = '-';
        if (overloadNode) overloadNode.textContent = '-';
        if (hrNode) hrNode.textContent = '-';
        if (caloriesNode) caloriesNode.textContent = '-';
        if (weightNode) weightNode.textContent = '-';
        if (mealsNode) mealsNode.textContent = '-';
        if (summaryNode) {
            summaryNode.innerHTML = `<i class="bi bi-activity"></i> ${currentLang === 'en' ? 'Forecast outlook will appear after generation.' : 'Прогноз стану з’явиться після генерації.'}`;
        }
        if (actionsNode) {
            actionsNode.innerHTML = '';
        }
        return;
    }

    const healthStatus = localizeHealthOutlookStatus(outlook.health.status);
    const trainingStatus = localizeTrainingOutlookStatus(outlook.training.status);
    const overloadLevel = localizeOverloadLevel(outlook.training.overload_level);
    const overloadRisk = Number(outlook.training.overload_risk || 0);
    const changePercent = Number(outlook.training.change_percent || 0);
    const cardioStatus = localizeCardioStatus(outlook.cardio?.status || 'stable');
    const hrPredicted = Number(outlook.cardio?.predicted_avg_hr || 0);
    const hrDelta = Number(outlook.cardio?.change_bpm || 0);
    const caloriesPredicted = Number(outlook.calories?.predicted_session_calories || 0);
    const caloriesDelta = Number(outlook.calories?.change_percent || 0);
    const weightStatus = localizeWeightStatus(outlook.weight_projection?.status || 'stable');
    const weightDelta = Number(outlook.weight_projection?.expected_change_kg || 0);
    const mealStatus = localizeMealAdjustment(outlook.nutrition?.meal_adjustment || 'maintain');

    if (healthNode) {
        healthNode.textContent = `${healthStatus} (${Math.round(Number(outlook.health.score || 0))}/100)`;
    }
    if (trainingNode) {
        trainingNode.textContent = trainingStatus;
    }
    if (changeNode) {
        const sign = changePercent > 0 ? '+' : '';
        changeNode.textContent = `${sign}${changePercent.toFixed(1)}%`;
    }
    if (overloadNode) {
        overloadNode.textContent = `${overloadLevel} (${overloadRisk}%)`;
    }
    if (hrNode) {
        const sign = hrDelta > 0 ? '+' : '';
        hrNode.textContent = `${cardioStatus} (${hrPredicted.toFixed(0)} bpm, ${sign}${hrDelta.toFixed(1)})`;
    }
    if (caloriesNode) {
        const sign = caloriesDelta > 0 ? '+' : '';
        caloriesNode.textContent = `${Math.round(caloriesPredicted)} kcal (${sign}${caloriesDelta.toFixed(1)}%)`;
    }
    if (weightNode) {
        const sign = weightDelta > 0 ? '+' : '';
        weightNode.textContent = `${weightStatus} (${sign}${weightDelta.toFixed(2)} kg)`;
    }
    if (mealsNode) {
        mealsNode.textContent = mealStatus;
    }

    const totalDays = forecasts.length || 7;
    if (summaryNode) {
        summaryNode.innerHTML = `<i class="bi bi-activity"></i> ${t('forecast.nextSummary', {
            days: totalDays,
            health: healthStatus.toLowerCase(),
            training: trainingStatus.toLowerCase(),
            risk: overloadLevel.toLowerCase()
        })}`;
    }

    const actionMap = {
        prioritize_recovery: 'forecast.actionPrioritizeRecovery',
        avoid_aggressive_progression: 'forecast.actionAvoidAggressive',
        progress_gradually: 'forecast.actionProgressGradually',
        maintain_consistency: 'forecast.actionMaintainConsistency',
        reduce_meal_size: 'forecast.actionReduceMealSize',
        add_recovery_snack: 'forecast.actionAddRecoverySnack',
        keep_balanced_intake: 'forecast.actionKeepBalancedIntake',
        hydrate_and_protein_focus: 'forecast.actionHydrateProtein'
    };

    const actionItems = [...(outlook.next_steps || []), ...((outlook.nutrition?.actions) || [])]
        .filter((item, index, array) => array.indexOf(item) === index)
        .map(item => t(actionMap[item] || 'forecast.actionMaintainConsistency'));
    if (actionsNode) {
        actionsNode.innerHTML = actionItems.map(text =>
            `<div class="recommendation-box"><i class="bi bi-arrow-right-circle"></i> ${text}</div>`
        ).join('');
    }
}

// ===== FORECAST =====

async function generateForecast() {
    if (!isAuthenticated()) {
        showStatus(t('status.requireLogin'), 'warning');
        return;
    }

    if (!currentData) {
        changePage('import');
        return;
    }

    const model = document.getElementById('modelSelect').value;
    const days = document.getElementById('daysSelect').value;

    const statusDiv = document.getElementById('forecast-status');
    statusDiv.innerHTML = `<div class="alert alert-info"><i class="bi bi-hourglass"></i> ${t('status.forecastStart')}</div>`;
    primeChartLoading(['chart-forecast', 'forecast-profile-factor-gauge', 'forecast-profile-recovery-gauge', 'forecast-profile-risk-gauge']);

    try {
        const response = await fetch(`${API_BASE}/forecast`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ model, days: parseInt(days) })
        });

        const data = await response.json();

        if (data.success) {
            renderForecastResults(data);
            statusDiv.innerHTML = `<div class="alert alert-success">${t('forecast.success')}</div>`;
        } else {
            statusDiv.innerHTML = `<div class="alert alert-danger">❌ ${localizeServerMessage(data.error)}</div>`;
        }
    } catch (error) {
        statusDiv.innerHTML = `<div class="alert alert-danger">❌ ${currentLang === 'en' ? 'Error' : 'Помилка'}: ${error.message}</div>`;
        console.error('Forecast error:', error);
    }
}

// ===== RECOMMENDATIONS =====

async function loadRecommendations() {
    if (!isAuthenticated()) {
        return;
    }

    if (!currentData) return;

    try {
        const response = await fetch(`${API_BASE}/recommendations`);
        const data = await response.json();

        if (data.success) {
            const personalDiv = document.getElementById('recs-personal');
            const personalList = Array.isArray(data.personal) ? data.personal : [];
            personalDiv.innerHTML = (personalList.length ? personalList : [t('recommendations.personalFallback')]).map(rec =>
                `<div class="recommendation-box"><i class="bi bi-person-check"></i> ${localizeTrainingRecommendation(rec)}</div>`
            ).join('');

            // Recovery
            const recoveryDiv = document.getElementById('recs-recovery');
            recoveryDiv.innerHTML = data.recovery.map(rec =>
                `<div class="recommendation-box"><i class="bi bi-check"></i> ${localizeTrainingRecommendation(localizeProfileRecommendation(rec))}</div>`
            ).join('');

            // Intensity
            const intensityDiv = document.getElementById('recs-intensity');
            intensityDiv.innerHTML = data.intensity.map(rec => 
                `<div class="recommendation-box"><i class="bi bi-check"></i> ${localizeTrainingRecommendation(rec)}</div>`
            ).join('');

            // Volume
            const volumeDiv = document.getElementById('recs-volume');
            volumeDiv.innerHTML = data.volume.map(rec => 
                `<div class="recommendation-box"><i class="bi bi-check"></i> ${localizeTrainingRecommendation(rec)}</div>`
            ).join('');

            renderRecommendationsSupportPanel();
            renderProfileEffectRecommendations(data.profile_effect || null);
        }
    } catch (error) {
        console.error('Recommendations error:', error);
    }
}

// ===== SUPPORT CHAT =====

function getSupportDefaultSuggestions() {
    return [
        t('support.quickRecovery'),
        t('support.quickLoad'),
        t('support.quickPlan')
    ];
}

function appendSupportMessage(role, text) {
    const container = document.getElementById('support-chat-messages');
    if (!container) return;

    supportChatHistory.push({ role, text });

    const roleLabel = role === 'user' ? t('support.you') : t('support.assistant');
    const item = document.createElement('div');
    item.className = `support-chat-item ${role}`;
    item.innerHTML = `
        <div class="support-chat-role">${escapeHtml(roleLabel)}</div>
        <div class="support-chat-bubble">${escapeHtml(text)}</div>
    `;

    container.appendChild(item);
    container.scrollTop = container.scrollHeight;
}

function renderSupportSuggestions(suggestions = null) {
    const container = document.getElementById('support-chat-suggestions');
    if (!container) return;

    const list = Array.isArray(suggestions) && suggestions.length ? suggestions : getSupportDefaultSuggestions();
    container.innerHTML = '';

    list.slice(0, 4).forEach(prompt => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'support-chat-suggest-btn';
        btn.textContent = prompt;
        btn.addEventListener('click', () => sendSupportMessage(prompt));
        container.appendChild(btn);
    });
}

function initSupportChat() {
    if (supportChatInitialized) return;

    const container = document.getElementById('support-chat-messages');
    if (!container) return;

    container.innerHTML = '';
    supportChatHistory = [];
    appendSupportMessage('assistant', t('support.welcome'));
    renderSupportSuggestions();
    supportChatInitialized = true;
}

function clearSupportChat() {
    supportChatInitialized = false;
    initSupportChat();
}

async function sendSupportMessage(prefilledMessage = '') {
    if (!isAuthenticated()) {
        showStatus(t('status.requireLogin'), 'warning');
        return;
    }

    const input = document.getElementById('support-chat-input');
    const sendBtn = document.getElementById('support-send-btn');
    if (!input || !sendBtn) return;

    const message = (prefilledMessage || input.value || '').trim();
    if (!message) return;

    appendSupportMessage('user', message);
    input.value = '';

    sendBtn.disabled = true;
    const originalBtn = sendBtn.innerHTML;
    sendBtn.innerHTML = `<i class="bi bi-hourglass-split"></i> ${t('support.thinking')}`;

    try {
        const response = await fetch(`${API_BASE}/support-chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message, lang: currentLang })
        });

        const data = await response.json();

        if (data.success) {
            appendSupportMessage('assistant', data.reply || t('support.failed'));
            renderSupportSuggestions(data.suggestions || []);
        } else {
            appendSupportMessage('assistant', localizeServerMessage(data.error || t('support.failed')));
        }
    } catch (error) {
        appendSupportMessage('assistant', `${t('support.failed')}: ${error.message}`);
    } finally {
        sendBtn.disabled = false;
        sendBtn.innerHTML = originalBtn;
    }
}

// Export functions
function exportCSV() {
    if (!isAuthenticated() || !currentData) return;
    window.location.href = `${API_BASE}/export/csv`;
}

function exportJSON() {
    if (!isAuthenticated() || !currentData) return;
    window.location.href = `${API_BASE}/export/json`;
}

Object.assign(window, {
    loginUser,
    registerUser,
    logoutUser,
    loadProfileData,
    saveProfile,
    addWorkout,
    checkSystemHealth,
    uploadFile,
    loadSampleData,
    generateForecast,
    loadRecommendations,
    sendSupportMessage,
    changePage
});


