# OK Ski

가는 법까지 알려주는 일본 스키장 지도와 가이드. 한국어, 영어, 일본어 사이트. 주소는 [okski.net](https://okski.net).

이 사이트의 개발 정보는 이 README에만 모은다.

## 구성

Python 3.13, Flask, Jinja, JavaScript, Google Maps. 패키지 목록은 `requirements.in`, 고정한 버전은 `requirements.txt`에 있다. 콘텐츠용 데이터베이스는 없고 마크다운을 JSON으로 만든다. Cloud Run에서 돌아간다. 구조는 다른 OK 사이트와 같은 틀을 쓴다.

## 로컬에서 실행

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt pytest
.venv/bin/python script/build_data.py
.venv/bin/python script/run_local.py
```

http://localhost:8080 을 연다. `run_local.py`는 Secret Manager에서 지도 키를 읽으므로 `gcloud` 로그인과 권한이 필요하다. 지도 키가 허용하는 로컬 주소는 8080번뿐이다.

키 없이 볼 때:

```bash
.venv/bin/gunicorn --bind 127.0.0.1:8080 app:app
```

## 테스트

```bash
.venv/bin/python -m pytest -q
```

## 폴더

```text
app/
  __init__.py                    앱 만들기
  content_loader.py              글, 지도 데이터, 언어별 주소
  routes/                        화면과 주소
  config.py                      이름, 필터, 다른 OK 사이트 링크
  i18n.py                        화면 문구 (ko, en, ja)
  content/<id>_<lang>.md         스키장 글
  content/guides/<id>_<lang>.md  가이드
  static/json/items_data.json    build_data.py가 만든 지도 데이터
  static/js/main.js              지도와 필터
  static/json/photos.json        저장한 사진의 주소와 출처
  static/images/logo.svg         로고
  templates/
script/                          데이터 만들기, 로컬 실행
tests/
```

## 주소

| 주소 | 내용 |
|---|---|
| `/` | 지도, 필터, 목록 |
| `/ski/<id>_<lang>` | 스키장 |
| `/guide`, `/guide/<id>_<lang>` | 가이드 |
| `/about`, `/privacy` | 소개, 개인정보 |
| `/api/resorts` | 지도 데이터 |
| `/api/reactions/<id>` | 좋아요 수 |
| `/events`, `/hq/api/users` | 방문 기록 (`visitkit/`). 읽기는 열쇠가 있어야 한다 |
| `/sitemap.xml`, `/robots.txt` | 검색 로봇용 |

## 언어

- 글 하나는 `_ko`, `_en`, `_ja` 파일 3개다. 파일 이름의 언어와 `lang`이 같아야 한다.
- 홈, 가이드 목록, 소개, 개인정보는 한국어가 기본이고 영어와 일본어는 `?lang=en`, `?lang=ja`를 붙인다.
- 언어 버튼, hreflang, 사이트맵은 있는 파일을 보고 저절로 만들어진다.
- 한 줄씩 옮기지 않고 그 언어 독자에게 맞게 쓴다. `place_id`, 좌표, `order`, `photo_n`, `date`, `checked`, `youtube_id`는 세 언어가 같아야 한다.
- 글 안의 사이트 링크는 같은 언어 글로 건다. 화면 문구를 더할 때는 `i18n.py`의 세 언어에 같은 이름으로 넣는다.

## 글 형식

스키장 글에는 `lang`, `title`, `lat`, `lng`, `categories`, `place_id`, `address`, `access`, `day_cost`, `summary`, `date`, `checked`, `sources`가 모두 있어야 한다. 하나라도 없으면 `build_data.py`가 멈춘다. `order`는 목록 순서다.

가이드 표지는 `photo_resort`(스키장 id)와 `photo_n`(몇 번째 가로 사진)으로 고른다. `photo_resort` 끝에는 가이드와 같은 언어를 붙인다. `categories`는 `app/config.py`에 있는 그 언어의 이름을 쓴다. 글을 고치면 `build_data.py`를 다시 돌린다.

## 글 규칙

1. 요금·시간은 운영사 공식 페이지에서 직접 본 것만 쓰고 `sources`에 넣는다.
2. 확인하지 못한 숫자는 쓰지 않고, 확인할 곳을 알려 준다.
3. 가 본 것처럼 쓰지 않는다. 가상의 필자를 만들지 않는다.
4. `checked`는 출처를 실제로 다시 본 날만 바꾼다. `updated`는 본문을 고쳤을 때만 바꾼다. `date`는 바꾸지 않는다.
5. 한 템플릿으로 글을 대량 생산하지 않는다.

## 사진

글에는 `place_id`만 둔다. 사진은 Cloud Storage에 저장한 것을 보여 주고, 주소와 출처(찍은 사람, Google 지도 링크, 신고 링크)는 `app/static/json/photos.json`에 있다. 출처는 사진 옆에 항상 표시하며 테스트가 이것을 확인한다.

## 설정

| 이름 | 용도 |
|---|---|
| `GOOGLE_MAPS_API_KEY` | 지도와 사진. Secret Manager에서 환경 변수로 연결한다. 키의 허용 주소에 `https://okski.net/*`가 있어야 한다 |
| `OKSKI_LIVE` | `1`이면 검색 공개와 GA4를 켠다. 없으면 모든 페이지가 `noindex` |
| `PORT` | 서버 포트. 기본 8080 |

키는 파일이나 코드에 쓰지 않는다.

## 배포

```bash
./deploy.sh --deploy-only --with-deploy
```

테스트를 통과하면 Cloud Run 서비스 `okski`에 소스 배포로 올리고 `OKSKI_LIVE=1`을 켠다. `--with-deploy`가 없으면 테스트만 한다. `.gcloudignore`는 앱 실행에 필요한 파일만 올린다. 글을 고쳤으면 먼저 `build_data.py`를 돌리고 커밋한다. 배포 뒤 `/`, 스키장 1곳, 가이드 1편, 지도와 사진을 확인한다. 검색 공개 상태라면 페이지에 `noindex`가 없는지도 본다.
