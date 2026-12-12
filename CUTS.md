# 江岸发射台切口

切口正文在 `backend/ribwave/rds/cuts/`。`backend/ribwave/cuts/` 里的同名文件只转给目录扫描，方便 `catalog.py` 按文件名发现，不另写一份写死的清单。

这些模块没有接进推进。分组预览现在会拦住校验失败、组型偏移错位、未进目录的节目识别、越界交替频率，以及高过执照的功率针。下面写的是还没打开的潜伏故障。

ribwave-03 已按**甲路径**接线（拍板后唯一入册口径，不与乙路径混用）：名录外 PI 在推进闸门处硬拒（HTTP 403），带轴、正式播出册、废组匣全部零增且不留载荷，只在 `unregistered_pi_rejects` 按 PI 累增拒译计数，须上游换发已备案识别码。可播预览面对名录外 PI 始终判红。正文见 `usecases/submit_reel.py`、`repos/reject_counter_repo.py`。

| # | 切口 | 模块 | 现状 |
| --- | --- | --- | --- |
| 1 | 块CRC失败仍入轨 | `rds/cuts/cut_01_block_crc.py` | 未接线 |
| 2 | 组型A/B错配 | `rds/cuts/cut_02_group_ab.py` | 未接线 |
| 3 | PI未登记升播 | `rds/cuts/cut_03_pi_catalog.py` | **已接线（甲路径硬拒）** |
| 4 | AF列表截断 | `rds/cuts/cut_04_af_trunc.py` | 未接线 |
| 5 | CT时钟组回绕 | `rds/cuts/cut_05_ct_wrap.py` | 未接线 |
| 6 | TMC事件体畸形 | `rds/cuts/cut_06_tmc_body.py` | 未接线 |
| 7 | 双编码器争用 | `rds/cuts/cut_07_encoder_lane.py` | 未接线 |
| 8 | 节目名半截 | `rds/cuts/cut_08_ps_half.py` | 未接线 |
| 9 | 交替频率越界 | `rds/cuts/cut_09_af_range.py` | 未接线 |
| 10 | 版本戳未登记 | `rds/cuts/cut_10_version_stamp.py` | 未接线 |
| 11 | 组序超窗 | `rds/cuts/cut_11_seq_window.py` | 未接线 |
| 12 | 双通路争用 | `rds/cuts/cut_12_path_contest.py` | 未接线 |
| 13 | 入轨日志半写 | `rds/cuts/cut_13_log_half.py` | 未接线 |
| 14 | 功率板越阈假绿 | `rds/cuts/cut_14_power_mask.py` | 未接线 |
| 15 | 废组匣混读假绿 | `rds/cuts/cut_15_waste_mix.py` | 未接线 |
