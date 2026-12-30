# JARVIS project status

Snapshot: `jarvis` branch, based on the checked-out source and manifests on 2026-12-29. Status describes evidence found, not a certification or guarantee that every feature works on every machine.

Batch A (audit) is closed for this status record: the dependency inventory and OpenJarvis comparison are recorded, with metadata gaps called out below.

| Part | Status | Code exists | Verified by us |
|---|---|---|---|
| A. Audit | **Done** | N/A - dependency/license inventory and OpenJarvis comparison are documented below. | No runtime check applies to this audit. Inventory is recorded; missing license metadata remains an open item, not an approval. |
| B. Models, tools, permissions | **Partial** | Yes - model catalog, tool registry, and capability/security boundaries. See [model_catalog.py](./src/ultron/intelligence/model_catalog.py), [tools](./src/ultron/tools/), and [capabilities.py](./src/ultron/security/capabilities.py). | Partially - live request was answered by `nvidia/nemotron-3.5-lightning-30b-a3b`; when its endpoint was forced unreachable, Ollama `qwen3.5:2b` answered. A live Notepad-close request required confirmation; "no" cancelled it, and Notepad remained open. Full provider/tool/permission matrix not run. |
| C. Windows automation | **Partial** | Yes - open app, open folder, and confirmed close-app actions, plus Pilot. See [pc_control.py](./src/ultron/server/pc_control.py), [assistant_tools.py](./src/ultron/server/assistant_tools.py), and [pilot_mode.py](./src/ultron/server/pilot_mode.py). | On this Windows setup, opened Notepad 5/5 times and confirmed each new window appeared; opened the `OpenUltron` folder 5/5 times and confirmed its File Explorer window; closed each test Notepad 5/5 times and confirmed its window disappeared. Added result-verification tests. Screen reading remains unverified/open; no screenshots were captured or sent to a cloud service. Broader app compatibility is not verified. |
| D. Android | **Partial** | Yes - Android app, commands, voice bridge, and Pilot accessibility service. See [android/README.md](./android/README.md), [CommandPlugin.kt](./android/src-tauri/gen/android/app/src/main/java/com/ultron/phone/CommandPlugin.kt), and [PilotService.kt](./android/src-tauri/gen/android/app/src/main/java/com/ultron/phone/PilotService.kt). | No - no Android device run is recorded. |
| E. Voice | **Partial** | Yes - speech input/output, wake-word, and voice-ID code. See [voice_io.py](./src/ultron/speech/voice_io.py), [ultron_desktop.py](./src/ultron/ultron_desktop.py), and [test_voice_id.py](./tests/test_voice_id.py). | No - live microphone, wake-word, and spoken-response behavior were not verified. |
| F. Memory and scheduling | **Partial** | Yes - persistent memory and reminder scheduling. See [memory service](./src/ultron/memory/service.py), [memory store](./src/ultron/memory/store.py), and [assistant_tools.py](./src/ultron/server/assistant_tools.py). | Memory verified on this Windows setup: three add → fresh-process recall → forget → fresh-process absence cycles against the configured Ultron SQLite store; the pre-existing memory count was preserved. The one-minute "drink water" reminder became due and was marked done without cancellation. Live desktop/API interaction is still unavailable: startup logs show Windows error 1455 (paging file too small) and native allocation failures. Recovery and proactive monitoring remain unverified. |
| G. Research and coding | **Partial** | Yes - deep-research and coding-agent implementations. See [deep_research.py](./src/ultron/agents/deep_research.py), [mini_swe_agent.py](./src/ultron/agents/hybrid/mini_swe_agent.py), and [evaluations guide](./docs/user-guide/evaluations.md). | No - no live research/coding benchmark was run on this setup. |
| H. Devices | **Partial** | Yes - NVIDIA, AMD, and Apple energy/GPU telemetry. See [energy_nvidia.py](./src/ultron/telemetry/energy_nvidia.py), [energy_amd.py](./src/ultron/telemetry/energy_amd.py), [energy_apple.py](./src/ultron/telemetry/energy_apple.py), and [gpu_monitor.py](./src/ultron/telemetry/gpu_monitor.py). | No - hardware telemetry was not verified on this setup. |
| I. Interface | **Partial** | Yes - React/Vite, Tauri desktop, and Android interfaces. See [frontend](./frontend/src/), [UltronPage.tsx](./frontend/src/pages/UltronPage.tsx), and [PhoneHud.tsx](./frontend/src/components/PhoneHud.tsx). | No - visual/accessibility behavior was not verified on this setup. |
| J. Certification | **Not started** | Yes - CI and a release checklist exist. See [CI workflow](./.github/workflows/ci.yml) and [release checklist](./docs/development/release-checklist.md). | No - no certification or conformance run is recorded. |

## A. Audit

### Relationship to OpenJarvis

The project README identifies OpenUltron as a derivative built on Stanford's OpenJarvis. It describes the OpenJarvis framework contribution as engines, agents, tools/registries, memory/storage, skills, connectors/channels, evaluations, learning, Rust security crates, CLI and base UI. It describes Ultron additions as the voice assistant, Android app and Pilot, desktop orb/tray, wake word, HUD, OmniRoute/local fallback, assistant brain and PC/browser tools, reminders/calendar/Gmail, screen reading, voice, Telegram voice notes, secret redaction and telemetry removal. See [README.md — Credits: OpenJarvis](./README.md#credits-openjarvis) and [NOTICE](./NOTICE).

This personal fork's documented addition is opening a folder by name; the implementation is in [assistant_tools.py](./src/ultron/server/assistant_tools.py). This does not claim ownership of OpenUltron or OpenJarvis.

### Direct dependency license inventory

Scope: direct Python requirements across required and optional groups in [pyproject.toml](./pyproject.toml), frontend runtime and development dependencies in [package.json](./frontend/package.json), locked Rust dependencies in the workspace/desktop/Android Cargo lockfiles, and declared Android Maven dependencies in [build.gradle.kts](./android/src-tauri/gen/android/app/build.gradle.kts). Python identifiers below are the license values reported by PyPI project metadata; frontend values are from [package-lock.json](./frontend/package-lock.json); Rust values are from locked crate metadata; Android values are from the artifact POMs. Entries are grouped to keep the inventory readable.

This is a manifest-level inventory, not legal advice or a compatibility approval. It does not inventory transitive dependencies. PyPI metadata did not state a license for `amdsmi`, `colbert-ai`, `dspy`, `openhands-sdk`, `torch`, or `viberbot`; `pymessenger` reported `UNKNOWN`. Those declarations need upstream clarification before relying on them for redistribution. Some declared Python packages are LGPL-licensed; review the applicable obligations for the intended distribution.

#### Python direct dependencies (100 unique package names across extras)

| Reported license | Direct packages |
|---|---|
| Apache 2.0 | `datasets`, `google-api-python-client`, `google-auth`, `google-auth-httplib2`, `google-auth-oauthlib`, `uiautomation`, `zeus-apple-silicon` |
| Apache 2.0 License | `transformers` |
| Apache License 2.0 | `line-bot-sdk` |
| Apache Software License | `kokoro`, `openwakeword`, `zulip` |
| Apache-2.0 | `anthropic`, `apple-fm-sdk`, `docker`, `google-genai`, `multidict`, `openai`, `playwright`, `pytest-asyncio`, `python-multipart`, `requests`, `sentence-transformers`, `tzdata`, `vllm` |
| Apache-2.0 AND MIT | `aiohttp` |
| Apache-2.0 OR BSD-3-Clause | `cryptography` |
| Apache-2.0 WITH LLVM-exception | `wasmtime` |
| Apache2.0 | `rank-bm25` |
| BSD | `nvidia-ml-py` |
| BSD 3-Clause License | `soundfile` |
| BSD License | `mkdocs`, `praw` |
| BSD-2-Clause | `icalendar`, `pygments` |
| BSD-3-Clause | `av`, `click`, `fsspec`, `httpx`, `lxml`, `psutil`, `pynvml`, `respx`, `uvicorn`, `websockets` |
| BSD-3-Clause AND 0BSD AND MIT AND CC0-1.0 | `numpy` |
| ISC | `mkdocstrings` |
| LGPL-3.0-only | `python-telegram-bot` |
| LGPL-3.0-only AND MIT | `edge-tts` |
| LGPL-3.0-or-later | `recurring-ical-events` |
| LGPLv3 | `pystray` |
| MIT | `croniter`, `ddgs`, `deepgram-sdk`, `faiss-cpu`, `fastapi`, `faster-whisper`, `filelock`, `gepa`, `litellm`, `mastodon.py`, `mkdocs-gen-files`, `mkdocs-literate-nav`, `mkdocs-material`, `mlx-lm`, `posthog`, `pre-commit`, `pydantic`, `pytest`, `pytest-cov`, `pytest-xdist`, `rich`, `rocketchat-api`, `ruff`, `slack-sdk`, `slixmpp`, `sounddevice`, `textual`, `tomlkit`, `twilio`, `urllib3` |
| MIT License | `discord.py`, `gspread`, `onnxruntime`, `pdfplumber`, `polars`, `pygemma`, `pynostr`, `tavily-python`, `twitchio`, `wandb` |
| MIT OR Apache-2.0 | `maturin` |
| MIT-CMU | `pillow` |
| Not declared in PyPI metadata | `amdsmi`, `colbert-ai`, `dspy`, `openhands-sdk`, `torch`, `viberbot` |
| Unknown in PyPI metadata | `pymessenger` |

#### Frontend direct dependencies (runtime and development)

| Reported license | Direct packages |
|---|---|
| MIT | `@base-ui/react`, `@tailwindcss/vite`, `@types/react`, `@types/react-dom`, `@vitejs/plugin-react`, `clsx`, `katex`, `motion`, `react`, `react-dom`, `react-markdown`, `react-router`, `recharts`, `rehype-highlight`, `rehype-katex`, `remark-gfm`, `remark-math`, `sonner`, `tailwind-merge`, `tailwindcss`, `tw-animate-css`, `vite`, `vite-plugin-pwa`, `vitest`, `zustand` |
| Apache-2.0 | `class-variance-authority`, `typescript` |
| Apache-2.0 OR MIT / MIT OR Apache-2.0 | `@tauri-apps/api`, `@tauri-apps/cli`, `@tauri-apps/plugin-autostart`, `@tauri-apps/plugin-dialog`, `@tauri-apps/plugin-global-shortcut`, `@tauri-apps/plugin-notification`, `@tauri-apps/plugin-process`, `@tauri-apps/plugin-shell`, `@tauri-apps/plugin-updater` |
| OFL-1.1 | `@fontsource-variable/geist` |
| ISC | `lucide-react` |
| Apache-2.0 AND MIT | `posthog-js` |

#### Rust direct crates (resolved by checked-in lockfiles)

| Reported license | Direct crates |
|---|---|
| MIT OR Apache-2.0 / Apache-2.0 OR MIT | `async-trait`, `futures`, `keyring`, `once_cell`, `parking_lot`, `pyo3`, `rand`, `regex`, `reqwest`, `serde`, `serde_json`, `sha2`, `tauri`, `tauri-build`, `tauri-plugin-autostart`, `tauri-plugin-dialog`, `tauri-plugin-global-shortcut`, `tauri-plugin-notification`, `tauri-plugin-process`, `tauri-plugin-shell`, `tauri-plugin-single-instance`, `tauri-plugin-updater`, `tempfile`, `thiserror`, `time`, `toml`, `toml_edit`, `url`, `uuid` |
| MIT | `dispatch`, `objc`, `rig-core`, `rusqlite`, `schemars`, `tokio`, `tokio-stream`, `tracing` |
| BSD-3-Clause | `ed25519-dalek` |
| Unlicense/MIT | `meval` |

The Rust workspace also depends on local `openjarvis-*` crates: `openjarvis-a2a`, `openjarvis-agents`, `openjarvis-core`, `openjarvis-engine`, `openjarvis-learning`, `openjarvis-mcp`, `openjarvis-python`, `openjarvis-recipes`, `openjarvis-scheduler`, `openjarvis-security`, `openjarvis-sessions`, `openjarvis-skills`, `openjarvis-telemetry`, `openjarvis-templates`, `openjarvis-tools`, `openjarvis-traces`, and `openjarvis-workflow`. These are repository workspace code, not third-party registry packages; their Cargo package metadata does not declare per-crate licenses. The repository-level Apache-2.0 license and upstream attribution are in [LICENSE](./LICENSE) and [NOTICE](./NOTICE).

#### Android direct Maven dependencies

| Reported license | Direct artifacts |
|---|---|
| Apache-2.0 | `androidx.webkit:webkit:1.14.0`, `androidx.appcompat:appcompat:1.7.1`, `androidx.activity:activity-ktx:1.10.1`, `com.google.android.material:material:1.12.0`, `androidx.lifecycle:lifecycle-process:2.10.0`, `com.google.ai.edge.litertlm:litertlm-android:0.21.0`, `androidx.test.ext:junit:1.1.4`, `androidx.test.espresso:espresso-core:3.5.0`, `com.google.zxing:core:3.5.3` |
| Eclipse Public License 1.0 | `junit:junit:4.13.2` |

The OpenUltron repository identifies its project license as Apache-2.0 in [LICENSE](./LICENSE); [NOTICE](./NOTICE) preserves upstream attribution. License metadata for dependencies should still be checked against the exact shipped artifacts and their notices before redistribution.
