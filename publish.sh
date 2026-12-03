#!/usr/bin/env bash
# 탄토탄토 예약 발행: src 브랜치의 빌드 소스로 사이트를 다시 만들고, 바뀐 게 있으면 main에 올린다.
# 블로그는 date가 오늘(KST) 이하인 글만 공개하므로, 공개일 아침에 돌리면 그날 글이 올라간다.
# 사용: bash publish.sh   (새 세션에서도 동작: 저장소를 받아 /home/claude 에 빌드 환경을 꾸린다)
set -euo pipefail
W=/home/claude
REPO=https://github.com/rhrmqdidtlrrhrmqdidtlr-lgtm/tantotanto-store
cd "$W"

# 1) 저장소 받기: main(공개 사이트) / src(빌드 소스)
[ -d "$W/tantotanto-store/.git" ] || git clone -q "$REPO" "$W/tantotanto-store"
git -C "$W/tantotanto-store" checkout -q main
git -C "$W/tantotanto-store" fetch -q origin main
git -C "$W/tantotanto-store" reset -q --hard FETCH_HEAD
rm -rf "$W/tt-src-run" && git clone -q --branch src --single-branch "$REPO" "$W/tt-src-run"

# 2) 빌드 환경 꾸리기
cp "$W"/tt-src-run/*.py "$W"/tt-src-run/template.html "$W/"
rm -rf "$W/logo" && cp -r "$W/tt-src-run/logo" "$W/logo"
mkdir -p /tmp/pt/package/dist/web/variable/woff2
cp "$W/tt-src-run/fonts/PretendardVariable.woff2" /tmp/pt/package/dist/web/variable/woff2/
rm -rf "$W/tantotanto" && mkdir -p "$W/tantotanto"
(cd "$W/tantotanto-store" && tar --exclude=.git -cf - .) | (cd "$W/tantotanto" && tar -xf -)
python3 -c "import PIL, fontTools, brotli" 2>/dev/null || pip install -q --break-system-packages pillow fonttools brotli

# 3) 빌드
BEFORE=$(ls "$W/tantotanto/blog" | grep '^konkuk-' | sort || true)
python3 make_all.py | grep -E 'blog:|font'
AFTER=$(ls "$W/tantotanto/blog" | grep '^konkuk-' | sort || true)
NEW=$(comm -13 <(echo "$BEFORE") <(echo "$AFTER") | tr '\n' ' ')

# 4) 배포
cp -r "$W/tantotanto/." "$W/tantotanto-store/"
cd "$W/tantotanto-store"
rm -f img/space-wide.webp img/space-ttt.webp
git add -A
if git diff --cached --quiet; then
  echo "RESULT: 바뀐 것 없음 (새로 공개된 글 없음)"
  exit 0
fi
git -c user.name=rhrmqdidtlrrhrmqdidtlr-lgtm -c user.email=304687993+rhrmqdidtlrrhrmqdidtlr-lgtm@users.noreply.github.com \
  commit -q -m "예약 발행: ${NEW:-사이트 갱신}

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01WPjn6QjyG16aK4jvVRvrk9"
git -c push.negotiate=true push -q origin main
echo "RESULT: 배포 완료 $(git log --oneline -1) | 새로 공개된 글: ${NEW:-없음}"
