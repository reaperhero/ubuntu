

cli
curl -fsSL https://raw.githubusercontent.com/multica-ai/multica/main/scripts/install.sh | bash

multica setup self-host --server-url http://localhost:3000 --app-url http://localhost:3000


multica daemon stop
multica daemon status --output json
multica daemon start