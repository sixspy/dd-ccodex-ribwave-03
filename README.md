# 江岸发射台（RibWave）

**所属领域**：系统与存储  
**子方向**：畸形字节流 · RDS/UECP 广播分组块

值机登录后，在 RDS 组投喂里推进四块分组，到分组预览核对校验，再看正式播出册、废组匣和发射功率板。

## 一键起

```bash
docker compose up -d --build
```

浏览器打开 http://127.0.0.1:15213  
工号 `rib01`，口令 `rib01`

台面六页：登录、RDS组投喂、分组预览、正式播出册、废组匣、发射功率板。

本机不打包镜像时：

```bash
pip install -r requirements.txt
set PYTHONPATH=backend
uvicorn ribwave.app:app --host 127.0.0.1 --port 15211
```

库文件默认在 `data/ribwave.sqlite`。容器里用 `RIBWAVE_DB=/data/ribwave.sqlite`。

## 接口

- `POST /api/studio/login` 工号和口令
- `GET /api/studio/me`
- `GET /api/studio/reels`
- `POST /api/studio/push` 带号、十六进制、备注
- `POST /api/studio/decode`
- `GET /api/studio/on-air`
- `GET /api/studio/scrap`
- `GET /api/studio/power`
- `GET /api/studio/reject-counters` 未备案 PI 硬拒计数（甲路径）

## 名录外台标口径（ribwave-03，甲路径）

节目识别码（PI）非零且不在 `pi_catalog` 的分组，在推进闸门即刻硬拒（HTTP 403）：
不写入台带轴、正式播出册、废组匣，分组载荷一处不留，只按 PI 在
`unregistered_pi_rejects` 累增拒译计数；须上游换发已备案识别码再推。
`/decode` 只读预览对名录外 PI 始终判红（`airable=false`、原因码 `PI_UNKNOWN`），
节目目录闸、正式播出册、可播预览面三处同源，不存在假绿。单次拒升判定预算
50ms（实测中位约 7ms）。
