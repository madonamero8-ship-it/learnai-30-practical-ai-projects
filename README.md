# Learn AI Academy — 30 Practical AI Applications & Reference Engineering Suite (MIT #32)

### معرض الـ 30 تطبيقاً عملياً حقيقياً للذكاء الاصطناعي والمحرّكات المرجعية المفتوحة المصدر — Learn AI Academy

[![CI](https://github.com/madonamero8-ship-it/learnai-30-practical-ai-projects/actions/workflows/ci.yml/badge.svg)](https://github.com/madonamero8-ship-it/learnai-30-practical-ai-projects/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-1BD979.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12-2FCEEC.svg)](pyproject.toml)
[![Zero Dependencies](https://img.shields.io/badge/Runtime%20Dependencies-Zero%20(Pure%20Stdlib)-0B1626.svg)](pyproject.toml)
[![Pytest](https://img.shields.io/badge/Pytest-65%2F65%20PASS-1BD979.svg)](tests/)

> **Official Open-Source Repository #32 by [Eng. Ibrahim Elghazaly](https://tantajobs.com/ibrahim-elghazaly)** (`AI Solutions Lead @ ELARABY Group` · `Founder @ Learn AI Academy`).
>
> This repository powers the **30 Official Practical Hands-On AI Applications & Capstone Builds** showcased live at **[tantajobs.com/student-projects](https://tantajobs.com/student-projects)** and taught step-by-step via **1-on-1 Live Online Coaching** across **Egypt, Saudi Arabia, UAE, Qatar, Kuwait, Bahrain, Oman, the Levant, Iraq, and Arabic speakers worldwide in Europe, the Americas, and Asia**.
>
> **بالعربية:** هذا المستودع المفتوح المصدر (رقم 32 بترخيص MIT من [م. إبراهيم الغزالي](https://tantajobs.com/ibrahim-elghazaly) — مؤسس **Learn AI Academy**) يجمع المحركات البرمجية المرجعية الموثّقة باختبارات Pytest ومخططات أتمتة n8n الإنتاجية التي تدعم **الـ 30 تطبيقاً عملياً حياً** على [معرض المشاريع التفاعلي](https://tantajobs.com/student-projects)، والتي تُبنى عملياً خطوة بخطوة بملكية كود 100% في التدريب الفردي المباشر **1-on-1 Live Online** للناطقين بالعربية في مصر والخليج والشام والعراق وأوروبا وأمريكا وآسيا.

---

## Quick Navigation · روابط سريعة

- **Live 30 Practical AI Apps Hub:** [https://tantajobs.com/student-projects](https://tantajobs.com/student-projects)
- **Forward Deployed AI Engineer (FDE) Arabic & English Guide:** [https://tantajobs.com/learn/forward-deployed-ai-engineer-arabic](https://tantajobs.com/learn/forward-deployed-ai-engineer-arabic)
- **Founder Profile — Eng. Ibrahim Elghazaly:** [https://tantajobs.com/ibrahim-elghazaly](https://tantajobs.com/ibrahim-elghazaly)
- **Zero-Dependency Python Reference Engines:** [`src/learnai_30/`](src/learnai_30/) (8 production modules)
- **Importable n8n v1 Automation Workflows:** [`workflows/`](workflows/) (2 production blueprints)
- **Automated Test Suite:** [`tests/`](tests/) (65/65 Pytest passing on Python 3.11 & 3.12)

---

## Master Catalog: All 30 Practical AI Applications Across 6 Tracks

Every entry below is an **official practical hands-on AI application or capstone reference build** from Learn AI Academy's 6 applied engineering tracks — live in the browser with verifiable open-source repositories.

### Track 1 — AI Agents & Private RAG (`وكلاء الـ AI والـ RAG`)

| # | Application (EN / AR) | Live Interactive App | GitHub Repository | Core Stack |
|---:|---|---|---|---|
| **01** | **Clinic WhatsApp Grounded RAG & Booking SaaS**<br>وكيل حجوزات العيادة والمراكز الطبية بواتساب | [Live Worker Demo](https://rag-whatsapp-saas-demo.madonamero8.workers.dev) | [`learnai-whatsapp-rag-saas`](https://github.com/madonamero8-ship-it/learnai-whatsapp-rag-saas) | FastAPI, Grounded RAG, WhatsApp, RBAC, n8n |
| **02** | **Private Local RAG OS with RBAC & PDPL Shield**<br>محرك البحث الذكي السيادي للشركات | [Live Interactive App](https://tantajobs.com/apps/private-local-rag-os) | [`arabic-enterprise-rag-os`](https://github.com/madonamero8-ship-it/arabic-enterprise-rag-os) · [`private_rag_rbac.py`](src/learnai_30/private_rag_rbac.py) | Local RAG, RBAC, MENA PII Guard, PDPL, Arabic TF-IDF |
| **03** | **Real Estate AI Lead Concierge (Egypt & GCC)**<br>وكيل المبيعات العقارية الذكي (مصر والخليج) | [Live Interactive App](https://tantajobs.com/apps/real-estate-ai-concierge) | [`real_estate_concierge.py`](src/learnai_30/real_estate_concierge.py) | AI Concierge, EGP/SAR/AED/QAR, Mortgage/Installments, CRM Webhook |
| **04** | **MENA E-Commerce AI & COD Risk War-Room**<br>وكيل متاجر التجارة الإلكترونية وكشف مخاطر الدفع عند الاستلام (COD) | [Live Interactive App](https://tantajobs.com/apps/ecommerce-cod-warroom) | [`mena-ecommerce-ai-warroom`](https://github.com/madonamero8-ship-it/mena-ecommerce-ai-warroom) · [`cod_risk_engine.py`](src/learnai_30/cod_risk_engine.py) | COD Risk Engine (0–100), City RTO Tables, Arabic WhatsApp Confirm |
| **05** | **Bilingual HR CV Screener & Interview Copilot**<br>مساعد الموارد البشرية وفحص السير الذاتية | [Live Worker Demo](https://hr-cv-copilot-demo.madonamero8.workers.dev) | [`learnai-hr-cv-copilot`](https://github.com/madonamero8-ship-it/learnai-hr-cv-copilot) | FastAPI, MENA Blind-Screening PII Guard, Weighted Rubric |

### Track 2 — n8n Business & Sales Automation (`أتمتة المبيعات و n8n`)

| # | Application (EN / AR) | Live Interactive App | GitHub Repository | Core Stack |
|---:|---|---|---|---|
| **06** | **n8n Automated Sales Pipeline & CRM Router**<br>نظام أتمتة إدارة المبيعات والـ CRM بـ n8n | [Live Interactive App](https://tantajobs.com/apps/n8n-sales-pipeline) | [`n8n_sales_pipeline_crm.json`](workflows/n8n_sales_pipeline_crm.json) | n8n v1, Webhooks, AI Lead Scoring, CRM, WhatsApp, Sheets |
| **07** | **Arabic/English Invoice AI Extractor & VAT Auditor**<br>مدقق الفواتير الضريبية بالذكاء الاصطناعي (ZATCA / FTA / ETA) | [Live Worker Demo](https://invoice-ai-automation-demo.madonamero8.workers.dev) | [`learnai-invoice-ai-automation`](https://github.com/madonamero8-ship-it/learnai-invoice-ai-automation) | FastAPI, ZATCA 15% / ETA 14% / FTA 5%, ERP Webhook |
| **08** | **60-Sec GCC & Egypt AI PDPL Compliance Audit**<br>فاحص الامتثال المؤسسي للذكاء الاصطناعي في الخليج ومصر | [Live Worker Demo](https://gcc-ai-compliance-audit.madonamero8.workers.dev) | [`learnai-gcc-ai-compliance-audit`](https://github.com/madonamero8-ship-it/learnai-gcc-ai-compliance-audit) | SDAIA PDPL, UAE PDPL, QDPPL, Egypt PDPL, Workers |
| **09** | **GCC & Egypt AI Build-vs-Buy & ROI Advisor**<br>مستشار قرار Build-vs-Buy وحاسبة عائد الاستثمار للـ AI | [Live Worker Demo](https://gcc-ai-build-vs-buy.madonamero8.workers.dev) | [`learnai-gcc-build-vs-buy-advisor`](https://github.com/madonamero8-ship-it/learnai-gcc-build-vs-buy-advisor) | FinOps ROI, SAR/AED/QAR/EGP, OpenAPI, MIT #29 |
| **10** | **24/7 WhatsApp Booking & Automated Reminder Engine**<br>نظام أتمتة حجوزات المطاعم والعيادات والسياحة بواتساب | [Live Interactive App](https://tantajobs.com/apps/whatsapp-booking-automation) | [`n8n_whatsapp_booking_reminder.json`](workflows/n8n_whatsapp_booking_reminder.json) | n8n v1, WhatsApp Webhook, Calendar Sync, T-24h & T-2h Reminders |

### Track 3 — Computer Vision & YOLO Camera Monitoring (`مراقبة الكاميرات و Vision`)

| # | Application (EN / AR) | Live Interactive App | GitHub Repository | Core Stack |
|---:|---|---|---|---|
| **11** | **Factory PPE Safety & Danger-Zone YOLO Monitor**<br>نظام مراقبة سلامة المصانع بالكاميرات (PPE YOLO) | [Live Interactive App](https://tantajobs.com/apps/factory-ppe-vision-monitor) | [`factory-vision-safety-os`](https://github.com/madonamero8-ship-it/factory-vision-safety-os) · [`vision_ppe_qc.py`](src/learnai_30/vision_ppe_qc.py) | YOLO Geometry, IoU/NMS, Polygon Intrusion, ISO-45001 |
| **12** | **Retail Footfall, Queue Length & Heatmap Vision**<br>محلل طوابير المتاجر والكثافة بالكاميرات | [Live Interactive App](https://tantajobs.com/apps/retail-queue-vision) | [`learnai-30-practical-ai-projects`](https://github.com/madonamero8-ship-it/learnai-30-practical-ai-projects) | Object Tracking, Heatmap, Queue SLA, Retail Analytics |
| **13** | **Smart ANPR License Plate & Parking Gate System**<br>نظام قراءة لوحات السيارات وبوابات الجراجات | [Live Interactive App](https://tantajobs.com/apps/smart-anpr-gate) | [`anpr_arabic_plates.py`](src/learnai_30/anpr_arabic_plates.py) | ANPR Vision, EG/SA/AE/QA Plates, Whitelist Gate, Billing |
| **14** | **Conveyor Belt Optical Defect Detection & QC**<br>نظام فحص جودة خطوط الإنتاج واكتشاف العيوب | [Live Interactive App](https://tantajobs.com/apps/industrial-defect-qc) | [`vision_ppe_qc.py`](src/learnai_30/vision_ppe_qc.py) | Optical QC, Bounding Boxes, DPMO, Six Sigma Yield, Pareto |
| **15** | **Arabic Document & ID OCR Structured Extractor**<br>استوديو استخراج البيانات من المستندات والبطاقات العربية | [Live Interactive App](https://tantajobs.com/apps/arabic-ocr-studio) | [`learnai-30-practical-ai-projects`](https://github.com/madonamero8-ship-it/learnai-30-practical-ai-projects) · [`private_rag_rbac.py`](src/learnai_30/private_rag_rbac.py) | Arabic OCR, Layout Parser, JSON/Excel Export, MENA PII Mask |

### Track 4 — AI Coding, Modern Websites, SaaS Apps & Playable Games (`مواقع وتطبيقات وألعاب`)

| # | Application (EN / AR) | Live Interactive App | GitHub Repository | Core Stack |
|---:|---|---|---|---|
| **16** | **Full Playable Browser Arcade Game Built with AI Coding**<br>لعبة تاكسي تفاعلية كاملة تعمل على المتصفح | [Live Worker Game](https://tanta-crazy-taxi.madonamero8.workers.dev) | [`learnai-30-practical-ai-projects`](https://github.com/madonamero8-ship-it/learnai-30-practical-ai-projects) | HTML5 Canvas, Game Physics, AI Coding, Cloudflare Edge |
| **17** | **Interactive Python 3.12 In-Browser Coding Lab**<br>معمل برمجة Python 3.12 التفاعلي داخل المتصفح | [Live Worker Lab](https://python-basics-lesson-1.madonamero8.workers.dev) | [`learnai-30-practical-ai-projects`](https://github.com/madonamero8-ship-it/learnai-30-practical-ai-projects) | Python 3.12, Pyodide WASM, Interactive IDE, Auto-Grader |
| **18** | **Interactive Modern AI Engineering Roadmap App**<br>تطبيق خريطة مسار الذكاء الاصطناعي التفاعلي | [Live Worker App](https://modern-ai-roadmap.madonamero8.workers.dev) | [`learnai-30-practical-ai-projects`](https://github.com/madonamero8-ship-it/learnai-30-practical-ai-projects) | Modern Web, Interactive UI, Cloudflare Workers, RTL Arabic |
| **19** | **Multi-Agent Code Security, Perf & Pytest Studio**<br>استوديو مراجعة الكود والـ DevOps متعدد الوكلاء | [Live Interactive App](https://tantajobs.com/apps/multi-agent-devops-studio) | [`arabic-multi-agent-devops-studio`](https://github.com/madonamero8-ship-it/arabic-multi-agent-devops-studio) | 4 AI Agents, OWASP Security, Dockerfile Audit, Auto-Pytest |
| **20** | **Full-Stack Clinic & Service Booking SaaS Portal**<br>منصة الحجز وإدارة العيادات والشركات (Smart SaaS) | [Live Interactive App](https://tantajobs.com/apps/clinic-saas-portal) | [`learnai-30-practical-ai-projects`](https://github.com/madonamero8-ship-it/learnai-30-practical-ai-projects) | SaaS Portal, Admin Dashboard, Slot Lock, Revenue KPIs |

### Track 5 — Data Analysis, SQL/BI & Enterprise FinOps (`تحليل البيانات و SQL/BI`)

| # | Application (EN / AR) | Live Interactive App | GitHub Repository | Core Stack |
|---:|---|---|---|---|
| **21** | **Interactive Browser Excel & Data Analysis Studio**<br>استوديو تحليل البيانات والإكسل التفاعلي | [Live Worker Lab](https://excel-basics-lesson-1.madonamero8.workers.dev) | [`learnai-30-practical-ai-projects`](https://github.com/madonamero8-ship-it/learnai-30-practical-ai-projects) | Excel Formulas, Data Cleaning, KPI Analytics, Interactive Lab |
| **22** | **Arabic LLM Token Tax & FinOps Benchmark 2026 (MIT #31)**<br>حاسبة ضريبة التوكنز العربية وتكلفة الـ LLM للمؤسسات | [Live Worker Calculator](https://arabic-token-tax-bench.madonamero8.workers.dev) | [`learnai-arabic-llm-token-tax-bench`](https://github.com/madonamero8-ship-it/learnai-arabic-llm-token-tax-bench) | tiktoken, 95/95 Pytest, FinOps, SAR/AED/QAR/EGP |
| **23** | **QuantAgent Reality Bench (25,000 Stochastic Runs · MIT #30)**<br>محاكي اختبار ضغوط وكلاء التداول على 5 أسواق عالمية | [Live Worker Simulator](https://quant-agent-reality-bench.madonamero8.workers.dev) | [`learnai-quant-agent-reality-bench`](https://github.com/madonamero8-ship-it/learnai-quant-agent-reality-bench) | 25,000 Simulations, Tadawul/DFM/EGX, Risk Metrics |
| **24** | **Executive MENA Sales & Inventory SQL BI Dashboard**<br>لوحة قرارات المبيعات والمخزون التفاعلية بـ SQL | [Live Interactive App](https://tantajobs.com/apps/executive-sales-sql-bi) | [`sql_bi_analytics.py`](src/learnai_30/sql_bi_analytics.py) | Safe Read-Only SQLite BI, Branch KPIs, Margin, Reorder Alerts |
| **25** | **Arabic Multi-Dialect CX Sentiment & Aspect Radar**<br>رادار تحليل تقييمات ومشاعر العملاء بالعربي | [Live Interactive App](https://tantajobs.com/apps/arabic-cx-sentiment-radar) | [`arabic_cx_sentiment.py`](src/learnai_30/arabic_cx_sentiment.py) | Egyptian/Gulf/Levantine Dialect NLP, Negation, 5 CX Aspects |

### Track 6 — GenAI Commercial Media & 8K Ads (`الميديا والإعلانات 8K`)

| # | Application (EN / AR) | Live Interactive App | GitHub Repository | Core Stack |
|---:|---|---|---|---|
| **26** | **GenAI Commercial Media & Video Production Lab**<br>منصة ورشة صناعة الميديا والإعلانات التجارية بالـ AI | [Live Pages Workshop](https://media-course-session-1.pages.dev) | [`learnai-30-practical-ai-projects`](https://github.com/madonamero8-ship-it/learnai-30-practical-ai-projects) | GenAI Video, Higgsfield, Premiere Pro, Commercial Ads |
| **27** | **8K Arabic Ad & Transparent Asset Pipeline (Nano Banana 3)**<br>خط إنتاج إعلانات 8K بالعربي بـ Google Nano Banana 3 | [Live Guide & Pipeline](https://tantajobs.com/learn/nano-banana-3-arabic-guide) | [`nano-banana-prompt-studio`](https://github.com/madonamero8-ship-it/nano-banana-prompt-studio) · [`genai_ad_engine.py`](src/learnai_30/genai_ad_engine.py) | Nano Banana 3, 8K Resolution, Arabic RTL Typography, PNG Alpha |
| **28** | **Product-Photo-to-Full-Ad Campaign AI Studio**<br>استوديو تحويل صورة المنتج إلى حملة إعلانية كاملة | [Live Interactive App](https://tantajobs.com/apps/product-to-ad-studio) | [`genai_ad_engine.py`](src/learnai_30/genai_ad_engine.py) | 8K Ad Prompt Builder, Storyboard, GCC & Egypt Copy |
| **29** | **AI Viral Reels/TikTok Script, Hook & Teleprompter Studio**<br>استوديو كتابة وتوقيت فيديوهات الـ Reels + Teleprompter | [Live Interactive App](https://tantajobs.com/apps/reels-script-hook-studio) | [`genai_ad_engine.py`](src/learnai_30/genai_ad_engine.py) | Viral Hooks, WPM Pacing Validator, RTL Arabic SRT Exporter |
| **30** | **Arabic Visual Explainer & Infographic Builder Studio**<br>استوديو تصميم الإنفوجرافيك والكاروسيل التعليمي بالعربي | [Live Interactive App](https://tantajobs.com/apps/arabic-visual-explainer-studio) | [`learnai-30-practical-ai-projects`](https://github.com/madonamero8-ship-it/learnai-30-practical-ai-projects) | Live SVG/PNG Builder, RTL Arabic, 1080×1350 Export |

> **Companion Live Workers Portal:** You can also explore the 6 official student capstone blueprints live at [student-capstones.madonamero8.workers.dev](https://student-capstones.madonamero8.workers.dev) and the GCC Executive AI ROI Calculator at [gcc-executive-ai-roi.madonamero8.workers.dev](https://gcc-executive-ai-roi.madonamero8.workers.dev).

---

## Inside This Repository: 8 Zero-Dependency Python 3.10–3.12 Engines + 2 n8n v1 Workflows

Every module in `src/learnai_30/` uses **100% Python standard library** (`math`, `re`, `sqlite3`, `dataclasses`, `datetime`, `collections`, `enum`) so teams, learners, and CI pipelines can install, inspect, and test everything in under 1 second with zero external package bloat.

| Module / Blueprint | Key Production Capabilities |
|---|---|
| [`src/learnai_30/private_rag_rbac.py`](src/learnai_30/private_rag_rbac.py) | Arabic Alef/Ta-Marbuta/tashkeel/numeral normalizer, TF-IDF cosine retrieval, pre-retrieval RBAC clearance & department isolation, MENA PII redactor (Egyptian 14-digit NID, Saudi 10-digit Iqama/NID, SA/EG/AE/QA IBAN, phones, emails), grounded refusal policy |
| [`src/learnai_30/cod_risk_engine.py`](src/learnai_30/cod_risk_engine.py) | 0–100 COD risk scoring with MENA city RTO baselines (Cairo, Giza, Riyadh, Jeddah, Dubai, Doha, Amman, etc.), repeat-buyer trust vs. return-history weighting, Arabic/English address completeness scorer, tailored Arabic WhatsApp confirmation generator |
| [`src/learnai_30/vision_ppe_qc.py`](src/learnai_30/vision_ppe_qc.py) | Exact bounding-box IoU, class-aware/agnostic NMS, ray-casting point-in-polygon danger-zone intrusion detection, ISO-45001 Factory PPE evaluator (helmet + vest + hazard zone), industrial Defect QC calculator (Yield %, DPU, DPO, DPMO, Six Sigma level, Pareto ranking) |
| [`src/learnai_30/anpr_arabic_plates.py`](src/learnai_30/anpr_arabic_plates.py) | Regex parser & normalizer for Egyptian, Saudi (bilingual Arabic↔Latin mapping), UAE (Emirate + code), and Qatari license plates; grace-period/hourly/daily-cap parking fee engine; VIP/Whitelist/Blacklist smart gate decision engine |
| [`src/learnai_30/arabic_cx_sentiment.py`](src/learnai_30/arabic_cx_sentiment.py) | Egyptian, Gulf, Levantine & MSA dialect detector; lexicon + clitic-aware negation (`مش`/`ومش`/`مو`/`مب`/`غير`) sentiment classifier; 5-aspect CX polarity classifier (`Delivery`, `Quality`, `Price`, `Support`, `Packaging`) & batch executive summary |
| [`src/learnai_30/sql_bi_analytics.py`](src/learnai_30/sql_bi_analytics.py) | Real in-memory `sqlite3` sales & inventory BI database, dual-layer safe read-only SQL guard (lexical check + native SQLite `set_authorizer`), branch KPIs, gross margin rollups, and days-of-cover reorder alerts |
| [`src/learnai_30/real_estate_concierge.py`](src/learnai_30/real_estate_concierge.py) | Egypt & GCC property matcher (currency & country isolated), exact 0% developer installment & amortized bank mortgage calculator, CRM/n8n webhook JSON payload builder (`HOT` / `WARM` / `NURTURE`) |
| [`src/learnai_30/genai_ad_engine.py`](src/learnai_30/genai_ad_engine.py) | 8K Nano Banana 3 commercial prompt builder with Arabic RTL typography lock & alpha PNG isolation mode, Reels/TikTok WPM pacing & 3-second hook validator, Premiere/CapCut `.srt` RTL subtitle exporter |
| [`workflows/n8n_sales_pipeline_crm.json`](workflows/n8n_sales_pipeline_crm.json) | Importable n8n v1 workflow: Webhook → Schema Validator (400) → AI Lead Score (Structured JSON + `autoFix`) → IF Hot Router (`>=75`) → CRM Deal → WhatsApp Follow-up → Google Sheets Log → Structured 200/5xx Responses (credential-safe, retries + `onError` wired) |
| [`workflows/n8n_whatsapp_booking_reminder.json`](workflows/n8n_whatsapp_booking_reminder.json) | Importable n8n v1 workflow: WhatsApp Webhook → Payload Validator → Arabic/English Booking Intent Parser → Google Calendar Slot Check → Event Creation → Immediate 200 Response → Async T-24h & T-2h WhatsApp Reminder Scheduler |

---

## Quickstart & Running Tests

```bash
git clone https://github.com/madonamero8-ship-it/learnai-30-practical-ai-projects.git
cd learnai-30-practical-ai-projects
pip install pytest
pip install -e .
python -m pytest -v
```

### Example: Running Multiple Reference Engines in Python

```python
from learnai_30 import (
    ClearanceLevel,
    CodOrder,
    CommercialAdBrief,
    Document,
    PrivateRbacRagEngine,
    SqlBiAnalyticsEngine,
    UserContext,
    analyze_cx_feedback,
    build_nano_banana_8k_prompt,
    evaluate_cod_risk,
    parse_arabic_plate,
)

# 1) Private Arabic RAG + RBAC + MENA PII Redaction
rag = PrivateRbacRagEngine([
    Document(
        doc_id="HR-01",
        title="سياسة الرواتب والتحويلات",
        content="للتواصل مع الموارد البشرية hr@company.sa، الآيبان SA4420000001234567891234.",
        department="hr",
        clearance=ClearanceLevel.CONFIDENTIAL,
    )
])
hr_user = UserContext("u1", "hr_lead", ClearanceLevel.CONFIDENTIAL, ("hr",))
print(rag.query("سياسه الرواتب والتحويلات", hr_user).answer)

# 2) MENA COD Risk Shield + Arabic WhatsApp Confirmation
cod = evaluate_cod_risk(CodOrder(
    order_id="ORD-901",
    customer_name="كريم",
    phone="+966551234567",
    city="الرياض",
    address="حي الملقا، شارع أنس بن مالك، مبنى 12",
    order_value_usd=135.0,
))
print(cod.risk_score, cod.risk_band, cod.action)

# 3) Arabic ANPR Plate Normalization (Saudi Arabic == Latin)
print(parse_arabic_plate("ب ر ق ٥٠٥٠", country_hint="SA").normalized)  # SA:BRG-5050

# 4) Multi-Dialect Arabic CX Sentiment & Aspect Mining
cx = analyze_cx_feedback("الخامة ممتازة أوي لكن التوصيل متأخر والكرتونة مفتوحة")
print(cx.dialect, cx.aspect_sentiments)

# 5) Safe Read-Only SQLite Executive BI Analytics
bi = SqlBiAnalyticsEngine()
print(bi.overall_gross_margin(), len(bi.reorder_alerts()))
bi.close()

# 6) 8K Nano Banana 3 Commercial Ad Prompt
spec = build_nano_banana_8k_prompt(CommercialAdBrief(
    brand_name="Learn AI Studio",
    product_subject="matte obsidian espresso machine",
    arabic_headline="قهوتك الذكية في ٣٠ ثانية",
))
print(spec.width_px, spec.height_px, spec.rtl_arabic_locked)
```

---

## Methodology: Forward Deployed AI Engineer (FDE)

> Read the full bilingual strategic guide: **[مهندس الذكاء الاصطناعي الميداني (Forward Deployed AI Engineer — FDE)](https://tantajobs.com/learn/forward-deployed-ai-engineer-arabic)**

Traditional isolated ticket-coding is rapidly being compressed by AI coding tools. In 2026, enterprises across Egypt, GCC, and global markets hire and reward **Forward Deployed AI Engineers (FDEs)** — engineers who sit directly with real operations, diagnose operational bottlenecks, and ship end-to-end production systems (Grounded RAG, n8n workflows, Computer Vision pipelines, safe SQL/BI tools, SaaS portals, and commercial GenAI creative pipelines) verified by automated tests and measurable business ROI.

| Dimension | Traditional Ticket-Coding | Forward Deployed AI Engineer (FDE) |
|---|---|---|
| **Daily Focus** | Waiting on isolated specs for narrow components | Sitting with operations and shipping complete end-to-end AI systems |
| **Stack Breadth** | Single framework disconnected from business data | Python + AI Coding + Private RAG/RBAC + n8n/WhatsApp + Computer Vision + SQL BI + GenAI Media |
| **Quality Bar** | Closing tickets without operational ownership | Automated Pytest suites, RBAC/PII guardrails, error-handled workflows, and measurable ROI |

---

## Global Arabic 1-on-1 Live Online Training · التدريب العملي الفردي المباشر أونلاين

All 30 practical applications in this repository are taught hands-on through **1-on-1 Live Online Coaching** with **[Eng. Ibrahim Elghazaly](https://tantajobs.com/ibrahim-elghazaly)** at **Learn AI Academy** — tailored flexibly to each learner's starting level, industry domain, and timezone, with **100% ownership of every codebase and deployed system**:

- **Egypt (مصر):** Cairo, New Cairo, Sheikh Zayed, Alexandria, Tanta, Delta & Upper Egypt
- **GCC (دول الخليج العربي):** Saudi Arabia (Riyadh, Jeddah, Khobar), UAE (Dubai, Abu Dhabi), Qatar (Doha), Kuwait, Bahrain, and Oman
- **Levant & Iraq (بلاد الشام والعراق):** Jordan, Lebanon, Palestine, Syria, and Iraq (Baghdad, Erbil, Basra)
- **Arabic Speakers Worldwide (الناطقون بالعربية عالمياً):** Europe (Germany, UK, France, Netherlands, Sweden), the Americas (USA, Canada), and Asia — scheduled flexibly across all time zones

Explore all live interactive systems at **[https://tantajobs.com/student-projects](https://tantajobs.com/student-projects)**.

---

## License & Citation

Released under the **[MIT License](LICENSE)** — Copyright (c) 2026 Eng. Ibrahim Elghazaly — Learn AI Academy.
See [`CITATION.cff`](CITATION.cff) for BibTeX/academic and architectural citation metadata.
