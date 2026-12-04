# FAstockFlow

Server-rendered Flask implementation of the FAstockFlow stock, FIFO, payment, outstanding, and inter-company control system.

## Local Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
flask init-db
flask seed-data
flask run
```

Default seeded admin credentials are controlled by `.env`:

- `ADMIN_EMAIL`
- `ADMIN_PASSWORD`

## Docker

```bash
cp .env.example .env
docker compose up -d --build
```

Open `http://localhost:8000`.

The container runs `flask init-db` and `flask seed-data` on startup. Both commands are idempotent for a fresh deploy and normal restarts.

## Ubuntu Docker Compose Deploy

Install Docker once on the server, then deploy from the repository:

```bash
sudo apt update
sudo apt install -y ca-certificates curl git
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo tee /etc/apt/keyrings/docker.asc >/dev/null
sudo chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | sudo tee /etc/apt/sources.list.d/docker.list >/dev/null
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo usermod -aG docker "$USER"
```

Log out and back in after `usermod`, then:

```bash
git clone https://github.com/orozone08-sketch/FML-AI-Stock.git
cd FML-AI-Stock
cp .env.example .env
nano .env
docker compose up -d --build
```

Pushes to `main` trigger the VM deployment workflow. The SSH deploy key runs
`/usr/local/bin/deploy-fml-ai-stock`, which fast-forwards `main`, rebuilds the
web container and waits for its `/login` health check. The workflow fails if
the origin does not become healthy. Check the public URL separately from the
GitHub runner, which can receive HTTP 403 from the public edge.
Cloudflare Worker deployments use a separate branch.

To deploy manually on the production VM:

```bash
cd /opt/FML-AI-Stock
git pull --ff-only origin main
docker compose -p fml-ai-stock up -d --build --wait --wait-timeout 90 web
curl --fail http://127.0.0.1:8000/login -o /dev/null
curl --fail https://fastockflow.in/login -o /dev/null
```

If the public site returns 502, check the origin and the web container first:

```bash
docker compose -p fml-ai-stock ps -a
docker compose -p fml-ai-stock logs --tail=100 web
```

## Notes

- MySQL is the production target.
- SQLite is supported for tests and quick local smoke checks.
- Stock is never edited directly. Opening stock, purchase, sale, and transfer documents create FIFO layers and ledger entries.
- On 2026-12-04, the origin was down because customer seeding matched only
  by code. A customer already existed under a different code with the same
  normalized name, so MySQL rejected the insert during startup. Seeding now
  preserves matching existing customers, and deployment waits for the origin
  login page.
