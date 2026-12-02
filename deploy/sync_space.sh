#!/bin/bash
# Assembles the chatbot files and pushes them to the Hugging Face Space (used by hand and by GitHub Actions).
set -e
: "${HF_USER:?Set HF_USER to your Hugging Face username}"
: "${HF_TOKEN:?Set HF_TOKEN to a Hugging Face write token}"
SPACE="${HF_SPACE:-northpeak-assist}"
DIR=/tmp/space-deploy
rm -rf "$DIR"
git clone "https://$HF_USER:$HF_TOKEN@huggingface.co/spaces/$HF_USER/$SPACE" "$DIR"
find "$DIR" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +
cp deploy/Dockerfile deploy/start.sh deploy/web.py deploy/requirements-deploy.txt "$DIR/"
cp deploy/README_SPACE.md "$DIR/README.md"
cp app.py rag.py assistant_config.yaml "$DIR/"
cp -R prompts data "$DIR/"
cd "$DIR"
git add -A
if git diff --cached --quiet; then echo "Nothing changed; nothing to deploy."; exit 0; fi
git -c user.name="EvalGate CD" -c user.email="cd@evalgate.local" commit -m "Deploy ${GITHUB_SHA:-manual}"
git push
echo "Pushed. Hugging Face is now rebuilding the Space."
