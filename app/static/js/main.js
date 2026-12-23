// 지도 마커와 필터. 스키장 카드는 서버가 미리 그려 두므로 스크립트가 없어도 읽을 수 있다.
const cards = [...document.querySelectorAll('#item-list .onsen-card')];
const buttons = [...document.querySelectorAll('.theme-button')];
let map, info, markers = [];

function popup(r) {
    const box = document.createElement('div');
    box.className = 'info-box-content';
    const add = (cls, text) => { const d = document.createElement('div'); d.className = cls; d.textContent = text; box.append(d); };
    add('info-box-title', r.title.split(':')[0]);
    add('info-box-address', `🚉 ${r.access}`);
    const a = document.createElement('a');
    a.className = 'info-box-link'; a.href = r.link; a.textContent = '상세보기 →';
    box.append(a);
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
    document.getElementById('map').innerHTML = '<p class="map-message">지도를 불러오지 못했습니다. 아래 목록을 이용해 주세요.</p>';
}

async function initMap() {
    const el = document.getElementById('map');
    const { resorts } = await (await fetch('/api/resorts')).json();
    map = new google.maps.Map(el, {
        center: { lat: 39.5, lng: 139.5 }, zoom: 6, maxZoom: 16, mapId: el.dataset.mapId,
        mapTypeControl: false, streetViewControl: false, fullscreenControl: false, gestureHandling: 'cooperative',
    });
    info = new google.maps.InfoWindow();
    markers = resorts.map(r => {
        const content = document.createElement('div');
        content.className = 'item-marker';
        placePhoto(r.place_id).then(({ img }) => content.append(img.cloneNode()), () => content.classList.add('no-photo'));
        const m = new google.maps.marker.AdvancedMarkerElement({
            position: { lat: r.lat, lng: r.lng }, title: r.title.split(':')[0], content, gmpClickable: true,
        });
        m.resort = r;
        m.addEventListener('gmp-click', async () => {
            const box = popup(r);
            info.setContent(box);
            info.open({ anchor: m, map });
            const found = await placePhoto(r.place_id).catch(() => null);
            if (found) box.append(photoCredit(found.photo, 'small', true));
        });
        return m;
    });
    show(document.querySelector('.theme-button.active').dataset.theme);
}

buttons.forEach(b => b.addEventListener('click', () => {
    show(b.dataset.theme);
    if (window.innerWidth < 768) document.getElementById('list-section').scrollIntoView({ behavior: 'smooth' });
}));
