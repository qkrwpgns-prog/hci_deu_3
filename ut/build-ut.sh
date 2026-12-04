#!/bin/sh
# design/prototype.html 을 고친 뒤 이 스크립트를 다시 돌리면 사람 UT용 파일이 새로 만들어져요.
# 사용: sh ut/build-ut.sh
cd "$(dirname "$0")/.." || exit 1
sed -e 's#<title>Baton 프로토타입</title>#<title>Baton 사람 UT</title>#' \
    -e 's#^<script>$#<script>window.UT_MODE = true;</script>\n<script>#' \
    design/prototype.html > ut/ut-prototype.html
echo "만들었어요: ut/ut-prototype.html"
