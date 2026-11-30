# Changelog

所有重要變更都會記錄在此檔案中。

格式基於 [Keep a Changelog](https://keepachangelog.com/zh-TW/1.0.0/)，
專案遵循 [語義化版本](https://semver.org/lang/zh-TW/)。

## [Unreleased]

> Working-tree metadata is `0.4.7`, but no `v0.4.7` tag or GitHub Release exists.
> This section becomes a released version only after the clean bundle, live
> cohort gates, CI, tag, and release artifacts are complete.

### Added

- **GPT-6 Luna 訂閱選項**：新增 `openai-codex-luna-6`（`gpt-6-luna`、low）。
  20 張公開 X 光的小型測試抓到 6/10 張肺炎，漏掉 4 張，其中 2 張未標示複核；
  這不是臨床準確率。詳見[驗證紀錄](docs/verification-2026-11-30.md)。
- **GitHub Pages published**：9 月 10 日由 `main` 部署成功，公開 URL 已以
  Edge/Playwright 驗證桌面與手機版、導覽、主控台與版面。網站發布不代表
  百例臨床驗收或新版執行檔完成；仍未建立 release tag。
- **Workflow/clinical limitation separation**：final report 完整覆蓋 checklist
  後只解除精確的 `pending_multipass_review` 工作流程標記，保留真正的
  臨床限制、缺漏與驗證警告；不模糊刪除舊版自由文字。
- **Astra low native subscription preset**：`openai-codex-astra` 選擇
  `openai/gpt-6-astra` / low，保持 OpenClaw-owned image agent；native OAuth
  fingerprint 變動時重新以公開 migration provider 匯入，不保留 Platform API key。
- **Real GUI capture safety**：Viewer 支援 Ctrl+O；正式截圖前後驗證視窗身分、
  位置、ROI 與遮擋，無法驗證就不傳送。`start.bat` 改用無主控台 `pythonw`。
- **Evidence-preserving refinements**：VT guard 不再從否定或鑑別文字推導診斷；
  crop 啟動预算參考前一階段實測耗時，並保留 final report 的預留時間。
- **2026-09-10 evidence**：Astra low 兩個不同案例已有三份有效 ROI 匯出；
  含重跑與 incomplete，另有遮擋失敗與首階段逾時，不宣稱百例或臨床通過。

- **Luna auth routes are explicit**：新增 `openai-codex-luna`（ChatGPT/Codex
  subscription OAuth、`openai-chatgpt-responses`、無 Platform API key）並保留
  `openai-luna`（`OPENAI_API_KEY`、`openai-responses`）；兩者都由 OpenClaw
  embedded agent 執行 `openai/gpt-5.6-luna`，不得混用 billing evidence。
- **128-case important multi-diagnosis frozen pair**：以 seed `1946247532`
  固定 128 張唯一 ECG（24 critical/104 warning、48 asserted/80 partially
  uncertain、每例至少 3 個 canonical diagnoses），inference/gold 分離並綁定
  pair id `7bdc87f6d184b321938a09e4f02335692fbda75a378127305742b6f41e8a46e0`；
  real App 批次尚未完成，不能宣稱 aggregate accuracy。
- **Partial-ECG v2 corpus**：建立 8 種 deterministic crop/mask/downsample
  變體與 answer-free manifest；8/8 只通過 mock schema/bbox/partial-input
  plumbing，真實 App/Luna 驗證仍待完成。
- **Canonical clinical knowledge registry**：七條 rules 以 YAML/schema 為單一
  維護來源，生成 human catalogue、agent steps、domain runtime 與 SQLite 速查投影；
  registry SHA-256 為
  `d22a03e037293636c86ca029452a8486f93f5625cb5655b3381088b8cc1fc22c`。

- **真實 Luna 桌面驗收證據**：在 2560×1600、Windows 150% DPI 的實機上，
  以 ROI `(19, 30, 1522, 1136)` 顯示本機受控 MEETI 評估 ECG，透過 OpenClaw
  subscription
  route 顯式覆寫為 `openai/gpt-5.6-luna`，完成五個影像回合並匯出四個診斷框、
  兩個 analysis-crop outline 與座標 audit；外部截圖維持 capture exclusion。
- **10,001-case resume scale gate**：以 10,001 個 case identity 驗證 completed／
  pending 集合完備且互斥、fingerprint 變動 fail closed，並保留小型 atomic disk
  checkpoint 測試；這是續跑與規模 plumbing 證據，不是 10,001 張臨床影像成果。
- **GitHub Pages 原始碼與操作文件**：重新建立 synthetic-only 產品網站、live evidence、
  安全邊界、安裝與 subscription/harness 操作頁，不公開 credentialed MEETI 影像。
  截至 2026-09-02，公開 Pages 尚未部署目前 branch 內容，因此不記為已發布網站。
- **Plugin 1.5.8**：同步 native harness metadata 與 runtime manifest，保留 OpenClaw
  `2026.7.1-2`、Gateway protocol 3–4 及 `connect`／`chat.send` 公開邊界。
- **OpenClaw-owned subscription route**：新增 `OpenAI Subscription via OpenClaw`
  profile；以固定版官方 `@openclaw/codex` 只做 OAuth migration，live inference
  使用 `openai-chatgpt-responses`，並驗證/記錄 OpenClaw ownership、停用 Platform
  API key、排除 Codex agent runtime 與平台執行檔
- **9,922 例 blinded paired supervisor**：答案分離的 inference/gold manifests、
  baseline→candidate 原子狀態、來源/manifest/scorer/protocol fingerprint、resume、
  ownership gate、paired bootstrap/random-sign 統計及完整 raw/tool/crop/review
  artifact；發布前 289 筆 run 明確中止，正式 run 只接受發布後 frozen commit
- **MultiPass 影像判讀時間軸**：compact coarse read、原圖 crop/refine、deterministic
  EKG row/lead probes、rhythm pass、ECGFounder reconciliation、final disposition，
  每個 OpenClaw turn 可要求 `fastMode` 並記錄 60/100/180 秒 SLA
- **專家 review package**：桌面與 eval 匯出 source/result/marked PNG/exact crops/
  coordinate audit；diagnostic finding 與 dashed-cyan analysis crop 分開呈現
- **ECGFounder deterministic rhythm evidence**：sidecar 輸出 lead-II R-R interval、
  median-RR heart rate、CV/RMSSD/range 與 regularity，明確限制為 supporting-only
  rhythm measurement，不推論 P wave/AF、不提供影像定位
- **四臂 MEETI 實驗協定**：明確分離 minimal control、clinical single-pass、
  MultiPass、MultiPass+ECGFounder，保存 manifest/case/scorer/protocol digest、
  tool/crop/probe trace、bbox audit、review PNG 與 provider blocker；真實完成門檻
  為 strict pass 0.75、mean partial credit 0.85
- **凍結 Gateway 啟動 smoke**：`--gateway-smoke` 會在隔離副本產生 runtime-only
  loopback token，等待 bundled OpenClaw migration、完成 authenticated WebSocket
  connect、乾淨停止並確認無殘留 listener
- **人工確認的區域問答寫回**：AI 框與人工框可送出 exact crop 結構化追問；OpenClaw 只能建議 `ADD`／`REVISE`／`RETRACT`，不能控制座標，須按 Apply 才寫回 report/overlay/export，並保留 `interactive_ai_review`、result revision、chat request id、local signal 與 reviewer confirmation audit
- **ECGFounder 全分數研究評估**：offline runner 可保留完整 150 statement scores，新增 exact ontology mapping、protocol/hash 完整性檢查、deterministic five-fold out-of-fold evaluator 與 JSON/Markdown evidence；live OpenClaw tool 仍限制最多 20 筆 supporting predictions
- **Eligibility-aware waveform coverage**：完整遍歷的 ECGFounder cohort 可在顯式
  `--allow-ineligible` 下排除被 pinned 品質閘門拒絕的波形，報告仍保留 coverage、
  artifact id 與原因；預設模式維持 fail-closed
- **工具證據 UI**：Settings 顯示 secret-free waveform assist 配置狀態，Report 的 Process tab 顯示 ECGFounder status、prediction count 與 calibration state
- **多趟放大判讀（resolution-aware）**：`application/multi_pass.py`（`MultiPassInterpreter`）以完整 ROI 解析度重讀異常區域精修 bbox；當區域在截到的像素中太小（≤4K 截圖無法有意義數位放大）時，改以 `domain/entities.py` 新增的 `AnalysisResult.zoom_hints` 提示醫師在 viewer 內放大重截，`presentation/overlay_window.py` 以藍色 hint 標籤呈現
- **CXR 10 軸系統性判讀**：`domain/modality_profile.py` 擴充 CXR checklist 與 validator 強制；skills（`dicom-cxr-analysis`、`dicom-ekg-analysis`）prompt 強化
- **辨識評分與 can't-miss gate**：`infrastructure/eval_harness.py` + `scripts/run-eval.py` 以標註資料集計算 軸×嚴重度覆蓋率、pertinent-negative recall，並對漏掉致命診斷（STEMI／張力性氣胸等）以非零碼讓 CI 失敗；對真實資料強化解析容錯（list 形式 checklist、WS 16 MiB、downscale、User-Agent）
- **可攜帶 USB 即插即用 + 自我檢查**：`infrastructure/app_paths.py`（凍結時 runtime 路徑錨定執行檔資料夾而非 `cwd`）、`__main__.py` `--selfcheck` 旗標、`gateway_manager.py` `verify_runtime()`（檢查 Node.js／OpenClaw runtime／可寫 base／config.yaml，不啟 GUI、不呼叫 LLM），`tests/smoke/test_packaging_bundle.py` 驗證
- **四大核心維護章程**：`AGENTS.md` 定義 Core 1 圖層互動、Core 2 OpenClaw harness、Core 3 Gateway 協定相容、Core 4 最小封裝；README 同步章節
- **Core 2 完整判讀 harness**：`image_harness_smoke.py`（截圖 → `chat.send` 影像附件 → event stream → artifacts）、`image_harness_validator.py`（gateway 合約 + 影像 payload 驗證）、`scripts/run-image-harness-smoke.py`、`scripts/verify-image-harness.py`
- **多影像模態註冊表**：`domain/modality_profile.py`（`ModalityRegistry` + `build_registry`），支援 config 擴充模態（EKG/CXR/CT_BRAIN 內建），16-key 結果 schema 驗證
- **OpenClaw runtime 管理**：`infrastructure/openclaw_runtime.py`（`MIN_SAFE_OPENCLAW_VERSION`、manifest、protocol 3 影像附件 frame）、`scripts/stage-openclaw-runtime.ps1`、`scripts/fetch-node.ps1`（portable node）
- **設定 UI 與持久化**：`presentation/settings_dialog.py`、`infrastructure/desktop_settings_store.py`、`infrastructure/openclaw_settings.py`、`infrastructure/env_file.py`
- **評估 harness 與視覺探針**：`infrastructure/eval_harness.py`、`infrastructure/vision_probe.py`、`scripts/run-eval.py`、`scripts/fetch-eval-datasets.py`
- **PyInstaller 最小封裝**：`dicom-overlay-agent.spec`（排除 numpy/scipy/matplotlib、裁剪 Qt 模組、UPX、windowed）、`scripts/build-exe.bat`
- **Pre-commit Hooks**: 新增 `.pre-commit-config.yaml`（16+ hooks）
  - ruff lint + format、mypy、bandit、gitleaks、conventional-commits
  - 4 個自訂 hook：commit-size-guard、memory-bank-reminder、skill-freshness-check、agent-freshness-check
- **Copilot Agents**: 14 個 `.agent.md` 自訂 agent
  - 付費 agent：architect、code、debug、audit、orchestrator、deep-thinker、researcher
  - 免費 agent：test-runner（GPT-5 mini）、context-loader（GPT-4.1）、ask
  - 審查委員會：review-panel + 3 reviewer subagents（Claude + GPT + Gemini 交叉審查）
- **Copilot Prompts**: 5 個可重複使用 prompt（code-audit、code-review、pre-commit、security-scan、skill-health-check）
- **新 Skills**: code-audit（深度審計）、skill-health-check（健康檢查）

### Fixed

- **影像判讀固定使用 OpenClaw**：匯入 Codex 登入時會加入未指定 runtime 的模型，
  導致 OpenClaw 自動載入 Codex plugin。現在不論重新匯入或沿用登入，所有
  `openai/*` 模型都會指定由 OpenClaw 執行。
- **桌面測試可指定影像類型**：App 預設為心電圖模式，桌面測試原本無法切換，
  會用心電圖提示詞判讀 X 光。App 與測試工具現在支援 `--modality`；
  App 遇到不支援的值會停止，不會改用預設模式。
- **臨床安全：拒絕使用未宣告支援影像的模型**：模型設定的 `input` 沒有 `image`
  或沒有寫 `input` 時，OpenClaw 會丟掉截圖且不報錯。實測純文字模型因此編造
  判讀，並把一張肺炎判為正常、不需複核。只要設定中的主要或備援模型是這種情況，
  Gateway 就會拒絕啟動。沒有寫在設定中的內建模型不在檢查範圍內。詳見
  [2026-11-30 驗證紀錄](docs/verification-2026-11-30.md)。
- **OpenAI-compatible endpoint 可以使用**：原本產生的設定會被 OpenClaw 拒絕；
  現在會宣告模型及 `text`、`image` 輸入。
- **OpenClaw 安裝**：執行 `npm ci` 前會檢查 Node.js 與 npm 版本。清理時若檔案被
  占用會重試；清理中斷後，下次會從已完成的副本繼續，不會再每次都失敗。
- **Windows 路徑過長**：準備 OpenClaw runtime 時不再複製 `.map` 檔，避免一般
  checkout 因超過 260 字元的路徑限制而無法打包。
- **Mock 評估**：補上必填的 `image_quality` 與 `next_steps`，
  `run-eval.py --mock --require-perfect` 可以通過。Mock 分數不代表準確率。

- **Gateway ownership 與 bbox audit 同路徑**：App-managed Gateway 原子寫入
  secret-free `ownership.json`，綁定 PID、port、token/launch-owner digest 與
  canonical absolute bbox audit path；只有完整匹配才 reuse，未知 listener 不接管、
  不終止，避免 Gateway/client 相對路徑不同而遺失有效 bbox receipt。

- **Refinement receipt 競態與 `confirm` 漏驗**：JSONL reader 不再消耗尚未完成的
  native audit 行；boxed turn 在 Gateway final 後最多等待 0.5 秒讓 Windows append
  可見，並把 `confirm` finding 的 bbox 納入 exact nonce／source／coordinate digest
  比對，避免成功 tool call 因 trace 競態觸發不必要重試或 artifact failure。
- **Precordial hypothesis anchoring**：任何可信 crop lead map 含 V1-V6 時，原本的
  hypothesis probe 也會進入平衡 precordial review，不增加模型 turn；PRWP 必須以
  V1-V4 缺乏預期 R/S transition 支持，V3/V4 R dominance 時撤回，且獨立檢查
  V2-V4 可重現的 T-wave／nonspecific ST-T morphology 與 noise confounders。沒有
  acute ST elevation／reciprocal change 只排除 acute pattern；nonspecific change
  必須跨 adjacent beats 與至少兩個 mapped related leads 重現，單導/noise 不報。
- **Core 2 contract 與邊界測試**：影像 smoke 現在要求同一 `chat.send` frame 內的
  non-empty PNG attachment、exact 16-key schema、ROI provenance、event correlation
  與 structured result；非有限、零面積、完全離圖 bbox 一律 fail closed。
- **Gateway 恢復與計費安全**：只重用通過公開 `connect` 驗證的既有 Gateway，
  不終止未知 PID；中斷後只在 acceptance 尚未發生時 bounded replay，避免重複
  subscription 請求，並修正 stale lock 與關閉時殘留程序。
- **OpenClaw staging 完整性**：保留七個 upstream first-run templates 並以 size／
  SHA-256 驗證；只裁除 PDB、tree-sitter C/H 與 foreign native payload，不刪除
  OpenClaw `dist` chunks、`quickjs-wasi` 或 `playwright-core`。
- **Crop/bbox 對位與 evidence binding**：crop-local bbox 先做 epsilon-safe 正規化
  再投影回 source frame；validator receipt 綁定最終 bbox multiset，低訊號、錯誤
  lead、越界、round-trip drift 或 rejected coarse box 均 fail closed
- **EKG 重複 finding**：study-level dedupe 只合併 exact-normalized rate/rhythm
  重複，優先保留真 rhythm strip/lead II grounded bbox；局部 ST morphology 永不
  因幾何重疊被折疊，並留下 retraction trace
- **真實模型 JSON 邊界**：新增有限、可稽核的 delimiter repair 與 parse retry，
  不完整 schema、無法復原 payload 與 timeout 仍保存為錯誤而非偽造判讀
- **MultiPass 報告一致性與 lead inventory**：no-delta refine 仍進行 final
  reconciliation；人工寫回同步 summary/triage/checklist；共用 typed parser
  正確辨認 `I`／`II`／`V1` 等 12-lead 名稱，避免 parser/UI/bbox 規則漂移
- **BBox evidence binding**：production receipt 改綁 exact source-image SHA、case
  nonce、turn/session 與 canonical coordinate digest；座標投影在進 overlay 前完成
  physical/logical round-trip，無效框 fail-closed
- **桌面首次 Gateway 啟動**：把 migration/startup 移出 Qt main thread，將
  180 秒 readiness budget 與推論 timeout 分離，並呈現 AI starting/ready/offline
  狀態；首次啟動自動建立本機 token，乾淨 bundle 不含 secret
- **空白區互動標註與多診斷誤合併**：低訊號 crop 不再能透過模型 `ADD`／`REVISE` 變成 finding；不同診斷標籤即使 bbox IoU 高也保持分離，不再只憑幾何位置合併
- **Windows stale Gateway lock**：改以 Win32 `OpenProcess/GetExitCodeProcess` 判斷 PID 存活，桌面程式與 MEETI runner 共用同一實作，修正異常中止後永遠誤判舊 PID 存活
- **多螢幕座標錯位（潛在 PHI 風險）**：主螢幕不在原點時 mss 截圖會擷取錯誤螢幕；新增螢幕原點 offset 貫穿 capture 與 control bar
- **modality 解析 fallback**：未知/缺漏 modality 改回退「請求時的 modality」並 log warning（不再靜默寫死 EKG）
- **config 字串防呆**：`checklist_keys`/`aliases` 單一字串不再被逐字元拆解

### Changed

- **Python 套件更新**：更新 `uv.lock` 中的所有套件，並將 Pillow 最低版本提高到
  13.0.0。`pip-audit` 找到的已知弱點由 92 個（其中 Pillow 60 個）降為 0 個。
  OpenClaw 維持 2026.7.1-2；其相依套件的弱點仍待另行升級，二進位發布限制不變。

- **2026-09-02 真實 App 負面證據**：frozen critical 首例的三次 Luna subscription
  桌面嘗試分別耗時 139.4/61.673/153.398 秒，記錄 74,786/37,811/87,694 total
  tokens；輸出依序為 0 findings、僅 possible LVH/5 列 checklist、以及一個
  `info` finding 且 `incomplete/review`。三次都漏掉 critical reference；對應
  US$0.0167878/0.00789884/0.0195664 僅是 API 等值估算，不是 subscription 扣款。
- **OpenClaw 2.x 暫緩**：`2026.8.2` 隔離副本通過 public Gateway
  `connect`/`chat.send` probe，但 core unpacked size 83.43→196.68 MiB，且 OAuth/
  config migration 與 state rollback gate 尚未閉合；維持 `2026.7.1-2` pin。
- **封裝數字維持可稽核**：最近 clean full bundle 仍是 2026-08-09 的
  385,883,674 B（368.01 MiB）。目前 `dist/` 含 10.156 MiB runtime residue，不作
  release evidence；安全減量與後續候選必須以 clean rebuild 實測，不能用約
  340.3 MiB 的算術推估當成果。

- **2026-08-27 實機結果邊界**：Luna run 耗時 146.915 秒，記錄 111,833 total
  tokens；subscription receipt 為零 API 計費，同量 token 依公開 Luna 價格換算
  約 US$0.017135。所有 bbox 無 clamp，最大 physical-edge drift ≤0.368 px。
  這次判讀錯把 gold 的 atrial fibrillation with slow ventricular response、
  prolonged QT、poor R-wave progression 與 inferior ST-T change 報成 sinus rhythm／
  possible LVH，因此是已記錄的 accuracy miss，不是臨床正確率成功案例；fresh
  unseen canary 結果仍待最終 release source 凍結後補入。
- **Pre-release bounded canary**：seed `20260828` 的 answer-free normal/warning
  兩例以 1,222-ID denylist 選樣，schema、bbox、SLA 全數通過且零 JSON repair；
  strict 1/2、mean partial 0.522、normal specificity 1.0。Warning 例看見異常
  R-wave progression 與 prominent anterior T waves，仍漏掉弱標籤 LVH／sinus
  rhythm。因 source fingerprint 為 `dirty=true`，只列 bounded evidence，不能
  取代 final frozen-source canary。
- **模型角色保持明確**：產品、Gateway seed 與 paired runner 的 release default
  仍為 `openai/gpt-5.4-mini`；本次 GPT-5.6 Luna 證據來自 OpenClaw-owned
  subscription 路徑上的顯式 `openai-codex` model override，未更改全域預設，
  Codex agent runtime 亦未取得影像判讀 ownership。
- **保守封裝瘦身**：已驗證 staged OpenClaw runtime 為 165.162 MiB，較先前
  stage 減少 19.804 MiB。v0.4.7 最終 full bundle 尚未乾淨重建，因此不預估
  總尺寸、launcher hash 或最終檔案數。
- **弱標籤計分**：asserted concepts 才可進 strict/cannot-miss/urgent；未否定的
  uncertain candidate 只在 incomplete weak report 取得半權重並獨立呈現，explicit
  normal/WNL 可輸出零異常 finding
- **2026-08-09 歷史真實證據**：32-case paired weak-label partial credit 0.253→0.480
  （bootstrap 95% CI `[+0.085,+0.368]`，random-sign `p=0.00449955`）；8-case
  unseen 通過 schema/bbox/crop/projection/artifact/SLA，但保留 2 個 urgent miss，
  因此不宣稱醫療準確率或臨床安全
- **2026-08-09 歷史 portable release**：harness/plugin `1.5.7`、OpenClaw `2026.7.1-2`、Node
  `v24.18.0`；完整 bundle 368.01 MiB、launcher 7.05 MiB，source suite
  `915 passed, 3 skipped`，另通過 4/4 packaged smoke 與 native capture smoke
- mock perfect gate 現在明確只驗證 label-derived protocol self-test；真實 provider
  quota/auth/parser 失敗保留為 infrastructure blocker，不轉成病例答錯或部分分數
- 正式臨床分數只使用 asserted references；weak/partial references 另列探索性
  recall，明確 normal/within-range ECG 不被強迫產生異常 finding
- OpenClaw 影像分析停用 web search/fetch；臨床影像只使用有界的 app-native
  bbox 工具與選配、驗證過的 ECGFounder waveform tool
- 桌面程式、Gateway seed 與 MEETI runner 預設模型統一為
  `openai/gpt-5.4-mini`；Luna 與其他 API provider 保留為顯式 profile
- `test-runner` agent 模型優先序改為 `GPT-5.5 mini → GPT-5 mini → GPT-4.1`
- ruff 設定忽略 `RUF001`/`RUF003`（zh-TW 全形標點為正確排版，非錯字）
- 遷移 4 個 `.chatmode.md` 至 `.agent.md` 格式
- 更新 `copilot-instructions.md`（agents 表、免費模型策略、hook 表）
- 更新 `git-workflow.md` bylaws（Pre-commit Hooks 章節）
- `pywin32` 改為 Windows-only 條件式依賴，修正 Linux/CI 安裝失敗
- `OpenClawClient` 在缺少本地 token 檔案時允許無 token 建立，用於 mock 測試與 CI
- GitHub Actions `ci.yml` 改為實際驗證跨平台安裝相容性、依賴完整性與 pytest

### Removed

- 移除已 deprecated 的 `.chatmode.md` 檔案（architect、ask、code、debug）

## [0.1.0] - 2025-12-15

### Added
- 初始化專案結構
- 新增 Claude Skills 支援
  - `git-doc-updater` - Git 提交前自動更新文檔技能
- 新增 Memory Bank 系統
  - `activeContext.md` - 當前工作焦點
  - `productContext.md` - 專案上下文
  - `progress.md` - 進度追蹤
  - `decisionLog.md` - 決策記錄
  - `projectBrief.md` - 專案簡介
  - `systemPatterns.md` - 系統模式
  - `architect.md` - 架構文檔
- 新增 VS Code 設定
  - 啟用 Claude Skills
  - 啟用 Agent 模式
  - 啟用自定義指令檔案
