# OKSki 설정. oktemplate/app/config.py와 같은 자리, 같은 역할.
FAMILY_SITE_ID = "okski"  # like counts and the visit log are stored under this name

SITE_CONFIG = {
    "project_name": "okski",
    "site_name": "OKSki",
    "site_url": "https://okski.net",
    "ga_id": "G-MG94ZHD1L0",  # 공개 상태(OKSKI_LIVE=1)에서만 불러온다
    "maps_id": "2938bb3f7f034d78f417ff66",  # 지도 키는 환경 변수 GOOGLE_MAPS_API_KEY로만 받는다
    "data_key": "resorts",
    "emoji": "⛷️",
    "schema_type": "SkiResort",
    "default_lang": "ko",  # 주소에 ?lang이 없는 첫 화면의 언어
    # 이 이름을 스키장 글의 categories에 그대로 쓴다. 세 언어의 글은 같은 줄의 이름을 같은 순서로 적는다
    "categories": [
        {"emoji": "🚄", "ko": "도쿄에서", "en": "From Tokyo", "ja": "東京から"},
        {"emoji": "🦀", "ko": "삿포로에서", "en": "From Sapporo", "ja": "札幌から"},
        {"emoji": "☀️", "ko": "당일치기", "en": "Day trip", "ja": "日帰り"},
        {"emoji": "🌙", "ko": "야간 스키", "en": "Night skiing", "ja": "ナイター"},
        {"emoji": "🔰", "ko": "초보 구역", "en": "Beginner area", "ja": "初心者エリア"},
        {"emoji": "♨️", "ko": "온천 마을", "en": "Hot spring village", "ja": "温泉街", "filter": False},  # 버튼은 만들지 않는다
    ],
    "all_label": {"ko": "전체", "en": "All", "ja": "すべて"},
    "family_sites": [
        {"emoji": "♨️", "name": "OK Onsen", "url": "https://okonsen.net/", "langs": ["en", "ko"],
         "desc": {"ko": "일본 온천·료칸", "en": "Onsen and ryokan", "ja": "温泉・旅館（英語）"}},
        {"emoji": "🍜", "name": "OK Ramen", "url": "https://okramen.net/", "langs": ["en", "ko"],
         "desc": {"ko": "일본 라멘 맛집", "en": "Ramen shops", "ja": "ラーメン店（英語）"}},
        {"emoji": "⛳", "name": "OKCaddie", "url": "https://okcaddie.net/", "langs": ["en", "ko", "ja"],
         "desc": {"ko": "일본 골프장 지도", "en": "Golf course map", "ja": "ゴルフ場の地図"}},
    ],
    "contact_url": "https://script.google.com/macros/s/AKfycbxpd0eFLhB3AaNW2nSGpGd6AB81ZeEGNcRvd6ntREoG8fD_tjIfdeW63VKMBee7GqEF/exec?site=okski",
    "footer_year": "2026",
}
