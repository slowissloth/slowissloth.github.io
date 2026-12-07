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

## 기여하기

음악에 관한 의견이나 사이트 개선 사항이 있다면 언제든 PR을 보내주세요!

## 연락처

- 이메일: 1996yyk@gmail.com

## 라이선스

© 2024 SlowisSloth. Some rights reserved.
