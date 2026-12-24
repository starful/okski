// 지도 마커와 필터. 스키장 카드는 서버가 미리 그려 두므로 스크립트가 없어도 읽을 수 있다.
const LANG = document.documentElement.lang;
const TEXT = {
    ko: { photo: '사진', report: '사진 신고', more: '상세보기 →', failed: '지도를 불러오지 못했습니다. 아래 목록을 이용해 주세요.' },
    en: { photo: 'Photo', report: 'Report photo', more: 'Details →', failed: 'The map could not be loaded. Please use the list below.' },
    ja: { photo: '写真', report: '写真を報告', more: '詳しく見る →', failed: '地図を読み込めませんでした。下の一覧をご利用ください。' },
}[LANG];
const cards = [...document.querySelectorAll('#item-list .onsen-card')];
const buttons = [...document.querySelectorAll('.theme-button')];
let map, info, markers = [];

// 저장한 구글 사진의 출처. 작성자, 원본, 신고 링크를 함께 건다
function photoCredit(photo) {
    const link = (text, url) => {
        const el = document.createElement(url ? 'a' : 'span');
        el.textContent = text;
        if (url) { el.href = url; el.target = '_blank'; el.rel = 'noopener nofollow'; }
        return el;
    };
    const credit = document.createElement('small');
    credit.append(`${TEXT.photo}: `);
    photo.by.forEach((a, i) => credit.append(i ? ', ' : '', link(a.name, a.url)));
    const source = link('Google Maps', photo.maps);
    source.translate = false;
    source.className = 'google-maps';
    credit.append(' · ', source);
    if (photo.report) credit.append(' · ', link(TEXT.report, photo.report));
    return credit;
}

function popup(r) {
    const box = document.createElement('div');
    box.className = 'info-box-content';
    const add = (cls, text) => { const d = document.createElement('div'); d.className = cls; d.textContent = text; box.append(d); };
    add('info-box-title', r.title.split(':')[0]);
    add('info-box-address', `🚉 ${r.access}`);
    const a = document.createElement('a');
    a.className = 'info-box-link'; a.href = r.link; a.textContent = TEXT.more;
    box.append(a);
    if (r.photo) box.append(photoCredit(r.photo));
    return box;
}

function show(theme) {
    const ok = themes => theme === 'all' || themes.includes(theme);
    cards.forEach(c => { c.hidden = !ok(c.dataset.themes.split('|')); });
    buttons.forEach(b => {
        b.classList.toggle('active', b.dataset.theme === theme);
        b.setAttribute('aria-pressed', b.dataset.theme === theme);
    });
    if (!map) return;
    info.close();
    const bounds = new google.maps.LatLngBounds();
    markers.forEach(m => {
        const on = ok(m.resort.categories);
        m.map = on ? map : null;
        if (on) bounds.extend(m.position);
    });
    if (!bounds.isEmpty()) map.fitBounds(bounds, { top: 60, right: 50, bottom: 80, left: 50 });
}

function mapFailed() {
    document.getElementById('map').innerHTML = `<p class="map-message">${TEXT.failed}</p>`;
}
window.gm_authFailure = mapFailed;

async function initMap() {
    const el = document.getElementById('map');
    const { resorts } = await (await fetch(`/api/resorts?lang=${LANG}`)).json();
    map = new google.maps.Map(el, {
        center: { lat: 39.5, lng: 139.5 }, zoom: 6, maxZoom: 16, mapId: el.dataset.mapId,
        mapTypeControl: false, streetViewControl: false, fullscreenControl: false, gestureHandling: 'cooperative',
    });
    info = new google.maps.InfoWindow();
    markers = resorts.map(r => {
        const content = document.createElement('div');
        content.className = 'item-marker';
        if (r.photo) {
            const img = new Image();
            img.src = r.photo.url;
            img.alt = '';
            content.append(img);
        } else content.classList.add('no-photo');
        const m = new google.maps.marker.AdvancedMarkerElement({
            position: { lat: r.lat, lng: r.lng }, title: r.title.split(':')[0], content, gmpClickable: true,
        });
        m.resort = r;
        m.addEventListener('gmp-click', () => {
            info.setContent(popup(r));
            info.open({ anchor: m, map });
        });
        return m;
    });
    show(document.querySelector('.theme-button.active').dataset.theme);
}

buttons.forEach(b => b.addEventListener('click', () => {
    show(b.dataset.theme);
    if (window.innerWidth < 768) document.getElementById('list-section').scrollIntoView({ behavior: 'smooth' });
}));
