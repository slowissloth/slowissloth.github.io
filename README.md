# 늘보의 음악평론

![늘보 로고](https://png.pngtree.com/png-vector/20240129/ourmid/pngtree-cute-brown-sloth-png-image_11566692.png)

## 소개

음악을 천천히 듣고 소리와 감상을 기록할 블로그입니다. 음악평론을 처음부터 채워나갈 예정입니다.

[Link : https://slowissloth.github.io/](https://slowissloth.github.io/)

## 게시글

현재 공개된 게시글은 없습니다.

## 기술 스택

- Jekyll
- Chirpy 테마

## 로컬 개발

Ruby 3.3.4, Bundler, Node.js, npm, Git이 필요합니다. `rbenv`를 사용하는 경우
저장소의 `.ruby-version`이 Ruby 버전을 선택합니다.

```bash
git clone --recurse-submodules https://github.com/slowissloth/slowissloth.github.io.git
cd slowissloth.github.io
rbenv exec bundle install # rbenv를 사용하지 않으면 bundle install
npm install
npm run build
bash tools/run.sh
```

브라우저에서 <http://127.0.0.1:4000>을 열면 됩니다. 글은 `_posts/`, 소개 페이지는
`_tabs/about.md`, 사이트 설정은 `_config.yml`에서 수정할 수 있습니다. JavaScript를
수정했다면 `npm run build`를 다시 실행하세요. 배포용 생성 및 검사는
`bash tools/test.sh`로 확인할 수 있습니다.

## 새 글 추가

`_posts/YYYY-MM-DD-title.md`에 아래 내용으로 시작하세요.

```markdown
---
title: "곡명 - 아티스트"
categories: [음악평론]
tags: [장르]
---

여기에 새 평론을 작성합니다.
```

## 근무표 갱신

홈에서 이번 주, [근무표](https://slowissloth.github.io/schedule/)에서 월별 일정을 봅니다.
매주 일요일 오전 7시 17분(한국 시간)에 GitHub Actions의 `Build and Deploy`가 실행됩니다.
바로 갱신하려면 Actions에서 같은 워크플로의 `Run workflow`를 열고
`master` 브랜치와 ‘근무표도 함께 갱신’을 선택하세요.

조회 주소, 그룹, 이름은 저장소의 Actions secrets에 각각 `ROSTER_ENDPOINT`,
`ROSTER_GROUP`, `ROSTER_NAME`으로 설정합니다. 원본 표는 저장하지 않습니다.
공개 파일 `assets/data/shifts.json`에는 갱신 시각과 이번 달 1일 이후의 날짜별 기호만 남습니다.
기호는 `_data/shift_codes.json`에서 관리합니다. 알 수 없는 기호가 나오거나 조회에 실패하면
이전 일정을 유지합니다. 파서 테스트는 Python 3.9 이상에서 다음 명령으로 실행합니다.

```bash
python3 -B -m unittest discover -s tools -p 'test_shifts.py'
```

## 기여하기

음악에 관한 의견이나 사이트 개선 사항이 있다면 언제든 PR을 보내주세요!

## 연락처

- 이메일: 1996yyk@gmail.com

## 라이선스

© 2024 SlowisSloth. Some rights reserved.
