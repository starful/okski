# OKSki 설정. oktemplate/app/config.py와 같은 자리, 같은 역할.
SITE_CONFIG = {
    "project_name": "okski",
    "site_name": "OKSki",
    "site_url": "https://okski.net",
    "tagline": "차 없이 가는 일본 스키장",
    "description": "기차와 버스로 가는 일본 스키장 지도. 가는 법, 버스 시간, 리프트권 가격을 공식 자료로 확인해 정리합니다.",
    "ga_id": "G-MG94ZHD1L0",  # 공개 상태(OKSKI_LIVE=1)에서만 불러온다
    "maps_id": "2938bb3f7f034d78f417ff66",  # 지도 키는 환경 변수 GOOGLE_MAPS_API_KEY로만 받는다
    "data_key": "resorts",
    "emoji": "⛷️",
    "schema_type": "SkiResort",
    # theme는 스키장 글의 categories 값과 같다
    "filter_buttons": [
        {"label": "전체", "theme": "all"},
        {"label": "🚄 도쿄에서", "theme": "도쿄에서"},
        {"label": "🦀 삿포로에서", "theme": "삿포로에서"},
        {"label": "☀️ 당일치기", "theme": "당일치기"},
        {"label": "🌙 야간 스키", "theme": "야간 스키"},
        {"label": "🔰 초보 구역", "theme": "초보 구역"},
    ],
    "family_sites": [
        {"emoji": "♨️", "name": "OK Onsen", "desc": "일본 온천·료칸", "url": "https://okonsen.net/?lang=ko"},
        {"emoji": "🍜", "name": "OK Ramen", "desc": "일본 라멘 맛집", "url": "https://okramen.net/?lang=ko"},
        {"emoji": "⛳", "name": "OKCaddie", "desc": "일본 골프장 지도", "url": "https://okcaddie.net/?lang=ko"},
    ],
    "footer_tagline": "차 없이 가는 일본 스키장 지도",
    "footer_year": "2026",
}
