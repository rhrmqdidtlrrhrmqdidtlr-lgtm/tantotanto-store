#!/usr/bin/env bash
# 이 작업 공간의 빌드 소스를 저장소 src 브랜치에 올린다. 사이트를 배포할 때마다 같이 돌린다.
# (예약 발행 작업은 src 브랜치로 빌드하므로, 여기를 안 올리면 예약 발행 때 최신 수정이 빠진다)
set -euo pipefail
W=/home/claude
S=$W/tt-src
REPO=https://github.com/rhrmqdidtlrrhrmqdidtlr-lgtm/tantotanto-store
if [ ! -d "$S/.git" ]; then
  if git ls-remote --exit-code --heads "$REPO" src >/dev/null 2>&1; then
    git clone -q --branch src --single-branch "$REPO" "$S"
  else
    mkdir -p "$S" && git -C "$S" init -q -b src && git -C "$S" remote add origin "$REPO"
  fi
fi
cp "$W"/{build.py,intl.py,blog.py,blog_posts.py,menu_data.py,make_all.py,template.html,publish.sh,sync_src.sh} "$S/"
mkdir -p "$S/fonts" && rm -rf "$S/logo" && cp -r "$W/logo" "$S/logo"
[ -f "$S/fonts/PretendardVariable.woff2" ] || cp /tmp/pt/package/dist/web/variable/woff2/PretendardVariable.woff2 "$S/fonts/"
cat > "$S/README.md" <<'EOF'
# tantotanto.store 빌드 소스 (src 브랜치)
공개 사이트는 main 브랜치. 이 브랜치는 빌드 스크립트와 글 원고.
- 글 원고: blog_posts.py (date가 오늘(KST) 이하인 글만 공개)
- 예약 발행: `bash publish.sh` (매일 아침 예약 작업이 실행)
- 글꼴: Pretendard (SIL Open Font License)
EOF
cd "$S"
git add -A
if git diff --cached --quiet; then echo "src: 변경 없음"; exit 0; fi
git -c user.name=rhrmqdidtlrrhrmqdidtlr-lgtm -c user.email=304687993+rhrmqdidtlrrhrmqdidtlr-lgtm@users.noreply.github.com \
  commit -q -m "빌드 소스 동기화

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01WPjn6QjyG16aK4jvVRvrk9"
git -c push.negotiate=true push -q -u origin src
echo "src: $(git log --oneline -1)"
