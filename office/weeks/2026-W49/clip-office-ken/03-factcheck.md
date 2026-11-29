# ผลตรวจข้อเท็จจริง: บั๊กด่วน 16:55 วันศุกร์ (ทีม Dev)

ตรวจเมื่อ 2026-11-29 · ไฟล์ที่ตรวจ: `02-script.md` + ข้อความทุกช่องใน `plan.json` (text / say / การ์ด / โพสต์อิท) · ไม่ได้แก้ไฟล์อื่น

## คลิป: บั๊กด่วน 16:55 วันศุกร์ (ทีม Dev) — ✅ ผ่าน

บนจอไม่มีข้อความผิด ไม่ต้องแก้ แต่มีเงื่อนไข 1 ข้อก่อนโพสต์: **ต้องเตรียมพรอมต์สำหรับคนเมนต์ "บั๊ก" ให้มีครบตามหัวข้อ "สิ่งที่ต้องอยู่ในพรอมต์" ด้านล่าง** (เพราะคำเตือนบนจอสั้นมาก รายละเอียดต้องไปอยู่ในพรอมต์)

| ประโยค / ข้ออ้าง | ผล | หลักฐาน / แหล่ง |
|---|---|---|
| โพสต์อิท 1: "1. ก๊อป error log / ลบรหัสผ่าน/คีย์ / ข้อมูลลูกค้าออก" + ฟอง 3-1 "ทำแค่[3 ขั้น] / แต่ห้ามแปะของลับ / เช็กกฎบริษัทก่อน" | ✅ ถูก และคำเตือนพอสำหรับบนจอ | **log มีของลับปนจริง:** มาตรฐาน OWASP ASVS ข้อ 7.1 บอกว่าห้ามเก็บรหัสผ่าน/ข้อมูลชำระเงินใน log และโทเคน session ต้องแฮชก่อน — แปลว่าในความเป็นจริง log หลายระบบยังมีโทเคน คีย์ อีเมล ไอดีลูกค้าหลุดอยู่ [OWASP ASVS V7](https://github.com/OWASP/ASVS/blob/master/4.0/en/0x15-V7-Error-Logging.md), [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · **แชตรุ่นฟรีเอาไปฝึก AI:** ChatGPT Free/Plus/Pro เปิดการแชร์ข้อมูลไว้เป็นค่าเริ่มต้น ปิดได้ที่ Settings > Data controls · Temporary Chat ไม่ถูกใช้ฝึกแต่เก็บได้ถึง 30 วัน [OpenAI Data Controls FAQ](https://help.openai.com/en/articles/7730893-data-controls-faq), [OpenAI Temporary Chat](https://help.openai.com/en/articles/8914046) · Claude Free/Pro/Max เปิดฝึกเป็นค่าเริ่มต้นตั้งแต่ ส.ค. 2025 ถ้ายอมเก็บ 5 ปี ถ้าปิดเก็บ 30 วัน [Anthropic](https://www.anthropic.com/news/updates-to-our-consumer-terms), [TechCrunch](https://www.techcrunch.com/2025/08/28/anthropic-users-face-a-new-choice-opt-out-or-share-your-data-for-ai-training/) · Gemini มีคนตรวจแชตบางส่วน ขอให้อย่าใส่ข้อมูลลับ [Gemini Privacy Hub](https://support.google.com/gemini/answer/13594961) · **นโยบายบริษัท:** กรณี Samsung ปี 2023 วิศวกรก๊อปซอร์สโค้ดทั้งโปรแกรมที่รันแล้ว error ไปวางใน ChatGPT (ตรงกับสถานการณ์ในคลิปเป๊ะ) จนบริษัทสั่งห้ามใช้ AI ภายนอก [Bloomberg](https://www.bloomberg.com/news/articles/2023-05-02/samsung-bans-chatgpt-and-other-generative-ai-use-by-staff-after-leak), [The Register](https://www.theregister.com/2023/05/02/samsung_generative_ai_ban/), [AI Incident Database #768](https://incidentdatabase.ai/cite/768/) — "ห้ามแปะของลับ" ครอบคลุมทั้งซอร์สโค้ดและ log และ "เช็กกฎบริษัทก่อน" อยู่ในฟองที่มีเสียงพากย์ คนดูเห็นชัดกว่าอยู่บนโพสต์อิท จึงพอ |
| โพสต์อิท 2: "2. ให้ AI อธิบาย / สาเหตุ + จุดที่ / น่าจะพัง" | ✅ ถูก (คำว่า "น่าจะ" ถูกต้องแล้ว ห้ามเปลี่ยนเป็น "บอกจุดที่พัง" เฉย ๆ) | งานวิจัยพบว่า stack trace เป็นข้อมูลที่ช่วย AI หาจุดพังได้ดีที่สุด แต่แม่นยำราว 49% ในชุดบั๊กมาตรฐาน [arXiv 2412.03905](https://arxiv.org/html/2412.03905v3) · งานวิจัยบั๊กแครชจริง 100 ตัว พบว่าการหาจุดพังเป็นคอขวด อัตราสำเร็จ 9–43% [arXiv 2312.10448](https://arxiv.org/pdf/2312.10448v2) · สาเหตุจริงมักไม่อยู่ในบรรทัดบนสุดของ log [arXiv 2501.18005](https://arxiv.org/abs/2501.18005v3) — สรุป: AI อธิบายได้จริงและช่วยได้มาก แต่เป็น "การเดาที่มีเหตุผล" ถ้าไม่เห็นโค้ดส่วนที่เกี่ยวหรือบั๊กมาจาก config/สภาพแวดล้อม จะเดาผิดบ่อย · log ยาวมากอาจเกินเพดานความยาวรุ่นฟรี (ตามผลตรวจรอบที่ 1) |
| โพสต์อิท 3: "3. สั่งเขียนเทสต์ / ให้บั๊กเกิดซ้ำก่อน / แล้วค่อยแก้" | ✅ ถูกหลัก | เป็นวิธีที่นักพัฒนาใช้กันจริง (regression test / test-driven bugfixing): เขียนเทสต์ที่ทำให้บั๊กเกิด → รันให้เห็นว่าพัง → แก้ → รันให้ผ่าน แล้วเก็บเทสต์ไว้กันบั๊กกลับมา [Evolveum: Test-Driven Bugfixing](https://docs.evolveum.com/midpoint/devel/testing/test-driven-bugfixing/), [Flavio Copes: Write a regression test](https://flaviocopes.com/courses/practical-debugging/write-a-regression-test/) · ข้อควรระวัง: ถ้าเทสต์ผ่านตั้งแต่ก่อนแก้ แปลว่าไม่ได้จับบั๊กจริง และห้ามเขียนเทสต์ที่ "ยืนยันผลผิด" ของบั๊ก — คำว่า "ให้บั๊กเกิดซ้ำก่อน" สื่อแล้วว่าต้องเห็นมันพังก่อน รายละเอียดใส่ในพรอมต์ |
| ฟอง 3-2: "AI ก็[พลาด]ได้ / อ่านโค้ด รันเทสต์ / ก่อน merge เสมอ" | ✅ ถูก ควรเก็บไว้ | Veracode 2025 ทดสอบโมเดลกว่า 100 ตัว พบโค้ดที่ AI เขียนมีช่องโหว่ระดับ OWASP Top 10 ใน 45% ของงานทดสอบ [Veracode](https://www.veracode.com/press-release/ai-generated-code-poses-major-security-risks-in-nearly-half-of-all-development-tasks-veracode-research-reveals/), [TechRadar](https://www.techradar.com/pro/nearly-half-of-all-code-generated-by-ai-found-to-contain-security-flaws-even-big-llms-affected) · งานวิจัย Stanford (ACM CCS 2023) พบคนที่ใช้ AI ช่วยเขียนโค้ดเขียนโค้ดไม่ปลอดภัยมากกว่า แต่กลับมั่นใจว่าปลอดภัยมากกว่า [arXiv 2211.03622](https://arxiv.org/abs/2211.03622v1) — คำเตือนนี้ตรงประเด็น |
| การ์ด "17:52 · เทสต์ผ่าน Bug #482 ปิดแล้ว" + ฟอง "18:10 ปิดคอม" (16:55 → 17:52 → 18:10) | ✅ สมเหตุสมผล | ราว 57 นาทีสำหรับบั๊กที่หาเจอจาก log, เขียนเทสต์, แก้, รีวิว เป็นไปได้สำหรับบั๊กไม่ซับซ้อน และสคริปต์ไม่ได้อ้างว่าเร็วกว่าปกติกี่เท่า เป็นแค่การเล่าเรื่อง · 18 นาทีหลังจากนั้นปิดคอมก็สมเหตุสมผล · "อีก 5 นาทีเลิกงาน" ตอน 16:55 = เลิก 17:00 ตรงกัน |
| การ์ดแชต "ด่วน / Bug #482 บนระบบจริง" · ตัวนับ "ลูกค้าแจ้งปัญหา 0 → 27" · "อืม ใช้ได้" · หัวหน้าเคน น้องเมย์ พี่บีม | ✅ เรื่องแต่ง (ไม่ได้อ้างเป็นเรื่องจริง) | – |
| มุก "แต่บนเครื่องฉัน / [รันได้]นะ…" | ✅ มุกในวงการจริง ไม่มีปัญหา | มุก "Works on my machine" มีมานานจนมี "ใบรับรองล้อเลียน" ตั้งแต่ปี 2007 [Coding Horror](https://blog.codinghorror.com/the-works-on-my-machine-certification-program/) |
| มุก "ใคร[deploy]วันศุกร์" | ✅ มุกในวงการจริง ไม่ใช่ข้ออ้าง | เป็นเรื่องที่วงการถกเถียงกันจริง (ฝ่ายหนึ่งห้าม deploy วันศุกร์ อีกฝ่ายว่าไม่จำเป็น) — คลิปใช้เป็นมุกบ่น ไม่ได้สอนว่าต้องห้าม จึงไม่มีปัญหา [The New Stack](https://thenewstack.io/deploy-on-friday-moratorium-doesnt-achieve-admirable-goal/), [Charity Majors](https://charity.wtf/2019/05/01/friday-deploy-freezes-are-exactly-like-murdering-puppies) |
| คำอังกฤษบนจอ: production, deploy, error log, merge | ✅ ใช้ถูกความหมาย | – |

- ต้องแก้: ไม่มี
- (ไม่บังคับ) ถ้าอยากให้ตรงกับของที่เจอใน log บ่อยที่สุด เปลี่ยนบรรทัดกลางโพสต์อิท 1 จาก "ลบรหัสผ่าน/คีย์" → "ลบรหัส/คีย์/โทเคน" (17 ตัวอักษร ยังไม่เกิน 18) — ของเดิมก็ไม่ผิด เพราะ "ห้ามแปะของลับ" ในฟองครอบคลุมแล้ว

### สิ่งที่ต้องอยู่ในพรอมต์ที่จะแจกคนเมนต์ "บั๊ก" (ต้องมีครบก่อนโพสต์)

1. **ก่อนวาง:** ลบ/แทนที่ รหัสผ่าน, API key, โทเคน (Bearer / session / JWT / cookie), connection string ฐานข้อมูล, อีเมล เบอร์ ไอดีลูกค้า, IP และชื่อเซิร์ฟเวอร์/URL ภายใน — แนะนำให้แทนด้วยคำว่า `<REDACTED>` แทนการลบทิ้ง จะได้ไม่ทำให้ AI งง
2. **เช็กกฎบริษัทก่อน** ว่าอนุญาตให้วางโค้ด/log ลง AI ภายนอกไหม ถ้าบริษัทมี AI ที่จัดให้ (แบบองค์กร) ให้ใช้ตัวนั้น
3. **ปิดการเอาแชตไปฝึก AI** (ChatGPT: Settings > Data controls หรือใช้ Temporary Chat · Claude: Settings > Privacy · Gemini: ปิด Keep Activity) และบอกตรง ๆ ว่าปิดแล้วข้อมูลก็ยังถูกเก็บไว้ช่วงหนึ่ง จึงยังต้องลบของลับอยู่ดี
4. **ส่งเฉพาะ log ช่วงที่เกี่ยว + โค้ดฟังก์ชันที่เกี่ยว** ไม่วางทั้งโปรเจกต์ (log ยาวมากอาจเกินเพดานรุ่นฟรี)
5. **สั่งให้ AI ตอบเป็น "สาเหตุที่เป็นไปได้ เรียงจากน่าจะที่สุด"** พร้อมบอกว่ามั่นใจแค่ไหน และบอกว่าต้องดูข้อมูลอะไรเพิ่ม — ไม่ให้ฟันธงข้อเดียว
6. **ขั้นเทสต์:** สั่งให้เขียนเทสต์ที่ทำให้บั๊กเกิดซ้ำ แล้ว **รันเองให้เห็นว่าพังก่อน** (ถ้าผ่านตั้งแต่ยังไม่แก้ = เทสต์ไม่ได้จับบั๊ก ให้กลับไปแก้เทสต์) · เทสต์ต้องเช็กผลที่ถูกต้อง ไม่ใช่เช็กว่าผลผิดยังผิดอยู่ · แก้แล้วรันเทสต์ทั้งชุด ไม่ใช่แค่ตัวใหม่
7. **ก่อน merge:** อ่านโค้ดที่ AI แก้ทุกบรรทัด ระวังช่องโหว่ความปลอดภัย และให้เพื่อนในทีมรีวิวตามขั้นตอนปกติของบริษัท
8. ห้ามพูดว่า "AI หาบั๊กได้ทุกตัว" หรือ "ใช้ได้กับทุกเจ้าทุกกรณี 100%"

### ความเสี่ยงลิขสิทธิ์/ความอ่อนไหว

- **ลิขสิทธิ์/แบรนด์:** ไม่มีปัญหา — ข้อความบนจอและใน `plan.json` ไม่มีชื่อแบรนด์ (ใช้ "แชตทีม", "แชต AI", "Bug #482") ไม่มีฉากซีรีส์ ไม่มีภาพ AI ของบุคคลจริง (ใช้หัวไดคัทของเจ้าของช่อง) · ข้อควรระวังให้ผู้กำกับภาพ: หน้าจอ `monitor: "error"` / `"code"` และการ์ด "แชตทีม" ต้องไม่ลอกหน้าตา โลโก้ หรือสีประจำของ VS Code, Slack, LINE, GitHub, Jira, ChatGPT, Claude, Gemini
- **นโยบายบริษัท/ข้อมูลรั่ว:** ความเสี่ยงกลาง แต่จัดการแล้ว — คลิปสอนเอา log ของบริษัทไปวาง AI ภายนอก (ตรงกับเคส Samsung) คำเตือนบนจอพอสำหรับคลิปสั้น เหลือแค่ต้องมีรายละเอียดครบในพรอมต์
- **ตัวละครพี่บีม (หนุ่มใจสาว):** ความเสี่ยงต่ำ — มุกในฉากนี้คือเรื่อง deploy วันศุกร์ ไม่ได้เอาเพศของตัวละครมาเป็นตัวตลก ให้คงแบบนี้ไว้
- **การเมือง/ศาสนา/ระหว่างประเทศ:** ไม่มี

### แหล่งอ้างอิง (รอบที่ 2)

- [OWASP ASVS V7 Error Logging](https://github.com/OWASP/ASVS/blob/master/4.0/en/0x15-V7-Error-Logging.md)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
- [OpenAI: Data Controls FAQ](https://help.openai.com/en/articles/7730893-data-controls-faq)
- [OpenAI: Temporary Chat](https://help.openai.com/en/articles/8914046)
- [Anthropic: Updates to our consumer terms](https://www.anthropic.com/news/updates-to-our-consumer-terms)
- [TechCrunch: Anthropic users face a new choice](https://www.techcrunch.com/2025/08/28/anthropic-users-face-a-new-choice-opt-out-or-share-your-data-for-ai-training/)
- [Google: Gemini Apps Privacy Hub](https://support.google.com/gemini/answer/13594961)
- [Bloomberg: Samsung bans ChatGPT after leak](https://www.bloomberg.com/news/articles/2023-05-02/samsung-bans-chatgpt-and-other-generative-ai-use-by-staff-after-leak)
- [The Register: Samsung generative AI ban](https://www.theregister.com/2023/05/02/samsung_generative_ai_ban/)
- [AI Incident Database #768](https://incidentdatabase.ai/cite/768/)
- [arXiv 2412.03905: LLM bug localization with stack traces](https://arxiv.org/html/2412.03905v3)
- [arXiv 2312.10448: LLM กับบั๊กแครชจริง](https://arxiv.org/pdf/2312.10448v2)
- [arXiv 2501.18005: fault localization จาก crash log](https://arxiv.org/abs/2501.18005v3)
- [Evolveum: Test-Driven Bugfixing](https://docs.evolveum.com/midpoint/devel/testing/test-driven-bugfixing/)
- [Flavio Copes: Write a regression test](https://flaviocopes.com/courses/practical-debugging/write-a-regression-test/)
- [Veracode: 2025 GenAI Code Security Report](https://www.veracode.com/press-release/ai-generated-code-poses-major-security-risks-in-nearly-half-of-all-development-tasks-veracode-research-reveals/)
- [TechRadar: AI code security flaws](https://www.techradar.com/pro/nearly-half-of-all-code-generated-by-ai-found-to-contain-security-flaws-even-big-llms-affected)
- [Perry et al., Do Users Write More Insecure Code with AI Assistants? (CCS 2023)](https://arxiv.org/abs/2211.03622v1)
- [Coding Horror: Works on My Machine Certification](https://blog.codinghorror.com/the-works-on-my-machine-certification-program/)
- [The New Stack: Deploy on Friday moratorium](https://thenewstack.io/deploy-on-friday-moratorium-doesnt-achieve-admirable-goal/)
- [Charity Majors: Friday deploy freezes](https://charity.wtf/2019/05/01/friday-deploy-freezes-are-exactly-like-murdering-puppies)

หมายเหตุ: เว็บ help.openai.com เปิดตรงจากเครื่องนี้ไม่ได้ (ไม่อยู่ในรายการเว็บที่อนุญาต) ข้อมูลของ OpenAI ยืนยันจากผลค้นหาที่อ้างหน้าเดียวกัน

---

## รอบที่ 1 (เวอร์ชันสรุปคอมเมนต์)

### ผลตรวจข้อเท็จจริง: หัวหน้าเคนสั่งงาน 5 โมงเย็น

ตรวจเมื่อ 2026-11-29 · ไฟล์ที่ตรวจ: `02-script.md`

### คลิป: หัวหน้าเคนสั่งงาน 5 โมงเย็น — ✏️ ต้องแก้ (2 จุด)

ถ้าแก้ 2 จุดด้านล่างแล้วผ่าน ความหมายของคลิปไม่เปลี่ยน

| ประโยค / ข้ออ้าง | ผล | หลักฐาน / แหล่ง |
|---|---|---|
| โพสต์อิท 2: "วางในแชต AI / สั่ง: จัดกลุ่มคำบ่น" (AI แชตรุ่นฟรีรับคอมเมนต์ยาว ๆ แล้วจัดกลุ่มได้) | ✅ ถูก แต่มีเงื่อนไข | ทำได้ในรุ่นฟรีทั้ง 3 เจ้า แต่รุ่นฟรีจำความยาวได้จำกัด: Gemini ไม่สมัครแพ็กเกจได้ 32k โทเคน (ราว 50 หน้า) [Google Help](https://support.google.com/gemini/answer/16275805) · ChatGPT Free ทั้งหมดราว 27K และส่วนที่ผู้ใช้พิมพ์ได้น้อยกว่านั้น [ChatGPT Pricing](https://chatgpt.com/pricing/) · Claude ฟรีจำกัดจำนวนข้อความ รีเซ็ตทุก 5 ชั่วโมง [Claude Help](https://support.claude.com/en/articles/8602283-about-free-claude-usage) — ภาษาไทยกินโทเคนเยอะ ถ้าคอมเมนต์ 300 อันยาว ๆ อาจต้องแบ่งวาง 2–3 รอบ (ไม่ต้องแก้บนจอ แต่ต้องเขียนไว้ในพรอมต์ที่จะส่งให้คนเมนต์) |
| ข้อจำกัดจำนวนครั้งต่อวันของรุ่นฟรี | ✅ ถูก (ไม่ได้พูดบนจอ) | ChatGPT Free ประกาศเลิกจำกัดจำนวนแชตข้อความทั่วไปเมื่อ ส.ค. 2026 [OpenAI Help](https://help.openai.com/en/articles/9275245-using-chatgpt-free-tier-faq), [PCWorld](https://www.pcworld.com/article/3208588/openai-is-finally-killing-chatgpts-text-chat-limits-for-free-users.html) · Claude ฟรีจำกัดเป็นรอบ 5 ชั่วโมง · Gemini ฟรีใช้ได้ระดับ "standard" [Google Help](https://support.google.com/gemini/answer/16275805) — งานนี้ใช้ 2–4 ข้อความ ไม่ติดเพดาน |
| โพสต์อิท 3: "สั่งต่อ: ทำเป็น / ตาราง 1 หน้า" | ✅ ถูก | การทำตารางตัวหนังสือในแชตเป็นความสามารถพื้นฐานที่รุ่นฟรีทำได้ ส่วนที่จำกัดในรุ่นฟรีคือการอัปไฟล์และการวิเคราะห์ข้อมูล [OpenAI Help](https://help.openai.com/en/articles/9275245-using-chatgpt-free-tier-faq) — บนจอไม่ได้พูดถึงไฟล์ Excel อยู่แล้ว จึงถูก |
| ฟอง: "ฉันทำแค่[3 ขั้น] / งาน 1 ชั่วโมง / เหลือ 10 นาที" | ❌ ผิด (ขัดกับเรื่องในคลิปเอง + เกินจริง) | (1) ในคลิปเองโดนสั่งงานตอนราว 17:00 แต่การ์ดบอก "ส่งสรุปให้หัวหน้าแล้ว 17:45" = ใช้ราว 45 นาที ไม่ใช่ 10 นาที (2) ถ้าต้อง "อ่านทวนก่อนส่ง" คอมเมนต์ 300 อันตามที่คลิปสอน 10 นาทีไม่พอ (3) งานวิจัยใน Science พบว่า ChatGPT ช่วยลดเวลางานเขียนลงเฉลี่ย 40% ไม่ใช่ 80% กว่า [MIT News](https://news.mit.edu/2023/study-finds-chatgpt-boosts-worker-productivity-writing-0714) — "เหลือไม่กี่นาที" ที่คนเขียนเสนอไว้ก็ยังเกินจริงและขัดกับเวลา 17:45 เหมือนเดิม |
| โพสต์อิท 1: "ก๊อปคอมเมนต์ / (ลบชื่อ-เบอร์ออก)" | ⚠️ ถูกแต่ยังไม่พอ | ข้อมูลที่วางในแชตรุ่นฟรีอาจถูกเอาไปฝึก AI: ChatGPT Free เปิดไว้เป็นค่าเริ่มต้น [OpenAI Data Controls](https://help.openai.com/en/articles/7730893-data-controls-faq) · Claude แบบบุคคลใช้แชตฝึก AI ถ้าผู้ใช้ยอม และเก็บไว้ได้ถึง 5 ปี [Anthropic](https://www.anthropic.com/news/updates-to-our-consumer-terms) · Gemini บอกตรง ๆ ว่ามีคนตรวจแชตบางส่วน ขอให้อย่าใส่ข้อมูลลับ [Google Gemini Privacy Hub](https://support.google.com/gemini/answer/13594961) · ร่างแนวปฏิบัติ PDPA ด้าน AI ของไทย (2026) ให้บริษัทห้ามพนักงานใส่ข้อมูลส่วนบุคคลลง AI สาธารณะ [Tilleke & Gibbins](https://www.tilleke.com/insights/thailand-issues-personal-data-protection-guidelines-for-ai-systems) · มีบริษัทใหญ่เคยสั่งห้ามพนักงานใช้ ChatGPT หลังข้อมูลหลุด โดยมีโทษถึงขั้นไล่ออก [Bloomberg](https://www.bloomberg.com/news/articles/2023-05-02/samsung-bans-chatgpt-and-other-generative-ai-use-by-staff-after-leak) — การลบชื่อ-เบอร์ช่วยได้ แต่คอมเมนต์ลูกค้าอาจเป็นข้อมูลลับของบริษัทได้อยู่ดี บนจอต้องเตือนให้เช็กกฎบริษัทก่อน |
| ฟอง: "ข้อสำคัญ [อ่านทวน] / ก่อนส่งทุกครั้ง / AI ก็พลาดได้" | ✅ ถูก | BBC ทดสอบให้ ChatGPT, Copilot, Gemini, Perplexity สรุปข่าว พบ 51% ของคำตอบมีจุดผิดสำคัญ และ 19% แต่งข้อมูลผิดขึ้นมาเอง [The Register](https://www.theregister.com/2025/02/12/bbc_ai_news_accuracy/) — เป็นคำเตือนที่ดี ควรเก็บไว้ |
| การ์ด: "คอมเมนต์ลูกค้าเดือนนี้ 0 → 300" / ฉากออฟฟิศ / หัวหน้าเคน พี่บีม น้องเมย์ | ✅ เรื่องแต่ง (เป็นมุกในเรื่อง ไม่ได้อ้างว่าเป็นเรื่องจริง) | – |

#### ต้องแก้

1. **ฟองฉาก 3 ใบแรก** (ขัดกับเวลา 17:45 ในคลิปเอง และเกินจริง)
   - เดิม: "ฉันทำแค่[3 ขั้น] / งาน 1 ชั่วโมง / เหลือ 10 นาที"
   - ใหม่:
     ```
     ฉันทำแค่[3 ขั้น]
     งานหลายชั่วโมง
     เหลือ 45 นาที
     ```
     (บรรทัดละ 16 / 14 / 13 ตัวอักษร — 45 นาทีตรงกับการ์ด "17:45" และรวมเวลาอ่านทวนแล้ว)
   - ข้อความยาวขึ้นนิดหน่อย ให้นักเขียนสคริปต์คำนวณเวลาอ่านใหม่ (ประมาณ 3.9 วิ ตอนนี้ให้ไว้ 3.8 วิ)

2. **โพสต์อิท 1** (ต้องเตือนเรื่องข้อมูลลูกค้า/กฎบริษัทบนจอ)
   - เดิม: "1. ก๊อปคอมเมนต์ / (ลบชื่อ-เบอร์ออก)"
   - ใหม่:
     ```
     1. ก๊อปคอมเมนต์
     ลบชื่อ-เบอร์ออก
     (เช็กกฎบริษัทก่อน)
     ```
     (บรรทัดละ 15 / 15 / 17 ตัวอักษร)

#### ต้องทำก่อนโพสต์ (ไม่ใช่บนจอ แต่ต้องอยู่ในพรอมต์ที่จะส่งให้คนเมนต์ "สรุป")

- ลบชื่อ เบอร์ อีเมล ที่อยู่ เลขออเดอร์ออกก่อนวาง และเช็กว่าบริษัทอนุญาตให้ใช้ AI ภายนอกไหม
- แนะนำให้ปิดการเอาแชตไปฝึก AI ก่อนใช้ (ChatGPT: ตั้งค่า > Data controls หรือใช้ Temporary Chat · Claude: ตั้งค่า > Privacy · Gemini: ปิด Keep Activity) และบอกด้วยว่าปิดแล้วก็ยังไม่ปลอดภัย 100%
- ถ้าคอมเมนต์ยาวเกินจนวางไม่ได้ ให้แบ่งวาง 2–3 รอบ แล้วสั่งให้รวมผล
- สั่งให้ AI ยกตัวอย่างคอมเมนต์จริงประกอบแต่ละกลุ่ม แล้วสุ่มเช็กจำนวนเอง (AI มักนับผิด)
- ห้ามพูดว่า "ใช้กับ AI ฟรีได้ทุกเจ้าทุกกรณี 100%"

#### ความเสี่ยงลิขสิทธิ์/ความอ่อนไหว

- **ลิขสิทธิ์/แบรนด์:** ไม่มีปัญหา — บนจอใช้ "แชต AI" และ "Team Chat" ไม่มีชื่อแบรนด์จริง ไม่มีฉากซีรีส์ ไม่มีภาพ AI ของบุคคลจริง (ใช้หัวไดคัทของเจ้าของช่องเอง) ข้อควรระวัง: หน้าจอ "ai" บนมอนิเตอร์ต้องไม่ลอกโลโก้ สีประจำแบรนด์ หรือหน้าตาแอปของ ChatGPT/Claude/Gemini ให้ผู้กำกับภาพเช็ก
- **นโยบายบริษัทของคนดู:** มีความเสี่ยงกลาง — คลิปสอนให้เอาข้อมูลลูกค้าของบริษัทไปใส่ AI ภายนอก ถ้าไม่เตือนอาจทำให้คนดูทำผิดกฎบริษัทหรือ PDPA และช่องโดนติว่าแนะนำผิด แก้ได้ด้วยข้อ 2 ด้านบน
- **การเมือง/ศาสนา/ระหว่างประเทศ:** ไม่มี มุกหัวหน้าสั่งงานใกล้เลิกงานเป็นเรื่องทั่วไป หัวหน้าเคนเป็นตัวละครแต่ง

#### แหล่งอ้างอิง (รอบที่ 1)

- [Google: Gemini Apps limits & feature availability](https://support.google.com/gemini/answer/16275805)
- [Google: Gemini Apps Privacy Hub](https://support.google.com/gemini/answer/13594961)
- [ChatGPT Pricing](https://chatgpt.com/pricing/)
- [OpenAI: ChatGPT Free Tier FAQ](https://help.openai.com/en/articles/9275245-using-chatgpt-free-tier-faq)
- [OpenAI: Data Controls FAQ](https://help.openai.com/en/articles/7730893-data-controls-faq)
- [PCWorld: OpenAI เลิกจำกัดแชตข้อความรุ่นฟรี](https://www.pcworld.com/article/3208588/openai-is-finally-killing-chatgpts-text-chat-limits-for-free-users.html)
- [Claude Help: About free Claude usage](https://support.claude.com/en/articles/8602283-about-free-claude-usage)
- [Anthropic: Updates to our consumer terms](https://www.anthropic.com/news/updates-to-our-consumer-terms)
- [MIT News: งานวิจัย Noy & Zhang, Science 2023](https://news.mit.edu/2023/study-finds-chatgpt-boosts-worker-productivity-writing-0714)
- [The Register: งานวิจัย BBC เรื่อง AI สรุปข่าวผิด](https://www.theregister.com/2025/02/12/bbc_ai_news_accuracy/)
- [Tilleke & Gibbins: แนวปฏิบัติ PDPA ด้าน AI ของไทย](https://www.tilleke.com/insights/thailand-issues-personal-data-protection-guidelines-for-ai-systems)
- [Bloomberg: Samsung ห้ามพนักงานใช้ AI หลังข้อมูลหลุด](https://www.bloomberg.com/news/articles/2023-05-02/samsung-bans-chatgpt-and-other-generative-ai-use-by-staff-after-leak)
