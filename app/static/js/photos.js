// 구글 플레이스 사진. 규정상 사진과 사진 주소는 저장할 수 없어 화면을 열 때마다 새로 받는다(저장하는 것은 place_id뿐).
// 사진 1장이 요금 1건이라 화면에 들어올 때만 부르고, 한 화면에서 같은 사진은 한 번만 받는다.
const photoCache = new Map();
const LANG = document.documentElement.lang;
const TEXT = {
    ko: { photo: '사진', report: '사진 신고', more: '상세보기 →', failed: '지도를 불러오지 못했습니다. 아래 목록을 이용해 주세요.' },
    en: { photo: 'Photo', report: 'Report photo', more: 'Details →', failed: 'The map could not be loaded. Please use the list below.' },
    ja: { photo: '写真', report: '写真を報告', more: '詳しく見る →', failed: '地図を読み込めませんでした。下の一覧をご利用ください。' },
}[LANG];

// 그 장소의 n번째 가로 사진 { url, photo }. 없으면 있는 것 중 마지막 사진
function placePhoto(placeId, n = 0) {
    const key = `${placeId}/${n}`;
    if (!photoCache.has(key)) photoCache.set(key, (async () => {
        if (!photoCache.has(placeId)) photoCache.set(placeId, (async () => {
            const { Place } = await google.maps.importLibrary('places');
            const place = new Place({ id: placeId });
            await place.fetchFields({ fields: ['photos'] });
            return place.photos || [];
        })());
        const all = await photoCache.get(placeId);
        const wide = all.filter(p => p.widthPx > p.heightPx);
        const photo = wide[n] || wide.at(-1) || all[0];
        if (!photo) throw new Error('사진 없음');
        const img = new Image(800, 450);
        img.src = photo.getURI({ maxWidth: 1000 });
        await img.decode();
        return { img, photo };
    })());
    return photoCache.get(key);
}

// 출처 표시. links가 참이면 작성자, 원본, 신고 링크를 함께 건다(카드는 통째로 링크라 글자만 쓴다).
function photoCredit(photo, tag, links) {
    const node = (text, url) => {
        const el = document.createElement(links && url ? 'a' : 'span');
        el.textContent = text;
        if (links && url) { el.href = url; el.target = '_blank'; el.rel = 'noopener nofollow'; }
        return el;
    };
    const credit = document.createElement(tag);
    credit.append(`${TEXT.photo}: `);
    photo.authorAttributions.forEach((a, i) => credit.append(i ? ', ' : '', node(a.displayName, a.uri)));
    const source = node('Google Maps', photo.googleMapsURI);
    source.translate = false;
    source.className = 'google-maps';
    credit.append(' · ', source);
    if (links) credit.append(' · ', node(TEXT.report, photo.flagContentURI));
    return credit;
}

async function fillPhoto(fig) {
    const { img, photo } = await placePhoto(fig.dataset.placeId, Number(fig.dataset.n));
    const box = fig.querySelector('div');
    const copy = img.cloneNode();
    copy.className = box.className;
    copy.alt = `${fig.dataset.alt} ${TEXT.photo}`;
    box.replaceWith(copy);
    fig.append(photoCredit(photo, 'figcaption', Boolean(fig.dataset.links)));
}

function mapsReady() {
    const seen = new IntersectionObserver(entries => entries.filter(e => e.isIntersecting).forEach(e => {
        seen.unobserve(e.target);
        fillPhoto(e.target).catch(() => { e.target.hidden = true; });
    }), { rootMargin: '100px' });
    document.querySelectorAll('[data-place-id]').forEach(f => seen.observe(f));
    if (window.initMap) initMap();
}

// 구글을 못 부르면 사진 자리를 접고 글만 보여 준다
function mapsFailed() {
    document.querySelectorAll('[data-place-id]').forEach(f => { f.hidden = true; });
    if (window.mapFailed) mapFailed();
}
window.gm_authFailure = mapsFailed;
