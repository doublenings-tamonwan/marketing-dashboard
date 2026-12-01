# ผลตรวจข้อเท็จจริง: ออฟฟิศนี้มีบั๊ก EP.2 "เครื่องหนูรันได้นะพี่"

ตรวจเมื่อ 2026-11-29 · ไฟล์ที่ตรวจ: `02-script.md` และทุกข้อความใน `plan.json` (text / say / การ์ด / โพสต์อิท) · ไม่ได้แก้ไฟล์อื่น

## คลิป: ออฟฟิศนี้มีบั๊ก EP.2 "เครื่องหนูรันได้นะพี่" — ✏️ ต้องแก้ (1 จุด)

ต้องแก้แค่การ์ด 11:40 จุดเดียว ความหมายของคลิปไม่เปลี่ยน ส่วนเงื่อนไขก่อนโพสต์คือ **ต้องเตรียมพรอมต์สำหรับคนเมนต์ "เช็ก" ให้ครบตามหัวข้อ "สิ่งที่ต้องอยู่ในพรอมต์" ด้านล่าง**

| ประโยค / ข้ออ้าง | ผล | หลักฐาน / แหล่ง |
|---|---|---|
| ฟอง 2-1 "งานน้องเมย์ขึ้น / [เซิร์ฟเวอร์]ทดสอบ / หน้าขาวทั้งหน้า" + การ์ด "เซิร์ฟเวอร์ทดสอบ · เปิดเว็บแล้วหน้าขาว" + ฟอง 3-2 "[เจอแล้ว] / เซิร์ฟเวอร์ทดสอบ / ขาดตัวแปร env 1 ตัว" | ✅ ถูก | **หน้าขาวเกิดได้จริง:** ตั้งแต่ React 16 ถ้ามี error ที่ไม่มีใครดักไว้ React จะถอดหน้าเว็บออกทั้งหมด (unmount ทั้งต้นไม้) จึงเห็นเป็นหน้าขาวทั้งหน้า [React: Error Boundaries](https://legacy.reactjs.org/docs/error-boundaries.html), [React blog: Error Handling in React 16](https://reactjs.org/blog/2017/07/26/error-handling-in-react-16.html), [Mozilla Bugzilla 1589265](https://bugzilla.mozilla.org/show_bug.cgi?id=1589265) · **ขาดตัวแปร env แล้วพัง:** ใน Vite ตัวแปรที่ไม่มีจะได้ค่า `undefined` [Vite: Env Variables and Modes](https://vitejs.dev/guide/env-and-mode) ถ้าเอาไปสร้างตัวเรียก API ตอนเปิดเว็บ โค้ดจะพังก่อนแสดงผล → หน้าขาว · **พบบ่อยจริง:** มีคนถามเรื่องนี้ซ้ำ ๆ ในฟอรัมของผู้ให้บริการแทบทุกเจ้า [Vercel Community](https://community.vercel.com/t/blank-page-after-deploy/28222), [Netlify Answers](https://answers.netlify.com/t/vite-react-build-is-blank/144573), [Railway](https://station.railway.com/questions/vite-app-import-meta-env-vite-apu-url-i-93f87706), [Microsoft Q&A](https://learn.microsoft.com/en-us/answers/questions/2263284/ive-tried-everything-why-wont-my-azure-static-web) (ไม่มีสถิติเป็นตัวเลข แต่บนจอก็ไม่ได้อ้างว่า "พบบ่อยที่สุด" จึงไม่เป็นปัญหา) · **เครื่องมีค่า เซิร์ฟเวอร์ไม่มี:** ไฟล์ `.env.local` ของ Vite ถูกตั้งให้ไม่ขึ้นไปพร้อมโค้ด (git ignore) และหลัก Twelve-Factor ก็ให้ค่าตั้งค่าแยกตามแต่ละที่ที่ติดตั้ง [12factor.net: Config](https://12factor.net/config) · คำว่า "ตัวแปร env" ใช้ถูกความหมาย |
| การ์ด "11:40 · ใส่ค่าครบ เซิร์ฟเวอร์ทดสอบผ่านแล้ว" | ⚠️ ย่อเกินไป ต้องแก้ | เว็บหน้าบ้านส่วนใหญ่ฝังค่าตัวแปรลงในไฟล์ตอน build: Vite แทนค่าตอน build [Vite](https://vitejs.dev/guide/env-and-mode) · Create React App ฝังค่าตอน build อ่านตอนรันไม่ได้ [CRA docs](https://create-react-app.dev/docs/adding-custom-environment-variables) · Next.js บอกตรง ๆ ว่าตัวแปร `NEXT_PUBLIC_` ถูกฝังตอน `next build` และ "หลัง build แล้วเปลี่ยนค่าไปก็ไม่มีผล" [Next.js docs](https://nextjs.org/docs/pages/guides/environment-variables) — ถ้าคนดูไปใส่ค่าในหน้าตั้งค่าเซิร์ฟเวอร์แล้วไม่ build/deploy ใหม่ เว็บจะยังหน้าขาวเหมือนเดิม และคน Dev ในเมนต์จะทักแน่ ใช้คำว่า "deploy ใหม่" ถูกทั้งสองแบบ (แบบฝังตอน build ระบบ deploy จะ build ใหม่ให้ · แบบอ่านค่าตอนรัน ก็ต้องเริ่มระบบใหม่อยู่ดี) |
| ฟอง 2-2 "แต่เครื่องหนู / [รันได้]นะพี่" + ฟอง 2-3 "ประโยค[ในตำนาน]" | ✅ มุกในวงการจริง | "Works on my machine" มีมานานจนมี "ใบรับรองล้อเลียน" ตั้งแต่ปี 2007 [Coding Horror](https://blog.codinghorror.com/the-works-on-my-machine-certification-program/) · พี่บีมแซวที่ประโยค ไม่ได้เอาเพศตัวละครมาเป็นมุก |
| โพสต์อิท 1 "1. บอก AI + error / เครื่องไหนผ่าน/พัง / ลบคีย์/รหัสก่อนวาง" + ฟอง 3-1 "ทำแค่[3 ขั้น] / แต่ห้ามวางค่าลับ / จากไฟล์ตั้งค่า" | ✅ ถูก คำเตือนบนจอพอ | ไฟล์ตั้งค่า/ตัวแปร env เป็นที่เก็บรหัสลับจริง: รายงาน GitGuardian ปี 2026 พบว่ารหัสลับ 1 ตัวกระจายอยู่ราว 8 ที่ในเครื่องเดียว รวมถึงไฟล์ .env [The Hacker News](https://thehackernews.com/2026/03/the-state-of-secrets-sprawl-2026-9.html) · ปี 2024 พบรหัสลับหลุดบน GitHub สาธารณะ 23.8 ล้านตัว และ 70% ของที่หลุดปี 2022 ยังใช้ได้ [GitGuardian 2025](https://blog.gitguardian.com/the-state-of-secrets-sprawl-2025/) · แชตรุ่นฟรีอาจเอาข้อมูลไปฝึก AI (ChatGPT/Claude เปิดไว้เป็นค่าเริ่มต้น · Gemini มีคนตรวจแชตบางส่วน) [OpenAI Data Controls FAQ](https://help.openai.com/en/articles/7730893-data-controls-faq), [Anthropic](https://www.anthropic.com/news/updates-to-our-consumer-terms), [Gemini Privacy Hub](https://support.google.com/gemini/answer/13594961) — บนจอเตือนสองชั้นแล้ว (โพสต์อิท + ฟองที่มีเสียงพากย์) · **"เช็กกฎบริษัท" ไม่บังคับบนจอ** เพราะต่างจาก EP.1 ตรงที่ของที่วางคือข้อความ error + ชื่อตัวแปร ไม่ใช่ข้อมูลลูกค้า (ไม่เข้าข่าย PDPA โดยตรง) แต่ **ต้องอยู่ในพรอมต์ และแนะนำให้ใส่ในแคปชันด้วย** (กรณี Samsung 2023 ที่วางโค้ดลง ChatGPT จนบริษัทสั่งห้าม [Bloomberg](https://www.bloomberg.com/news/articles/2023-05-02/samsung-bans-chatgpt-and-other-generative-ai-use-by-staff-after-leak)) |
| โพสต์อิท 2 "2. ให้ทำเช็กลิสต์ / สิ่งที่ต่างกันได้ / เวอร์ชัน/ตั้งค่า/OS" | ✅ ถูก พอสำหรับบนจอ | 3 หมวดนี้ครอบคลุมสาเหตุหลักของ "เครื่องฉันรันได้" และตัวแปร env อยู่ในหมวด "ตั้งค่า" อยู่แล้ว ตรงกับตอนจบของเรื่อง [12factor.net: Config](https://12factor.net/config) · รายการละเอียด (เวอร์ชัน Node/ไลบรารี, ไฟล์ lock, ตัวพิมพ์เล็กใหญ่ของชื่อไฟล์, แคช/build เก่า ฯลฯ) ใส่ในพรอมต์ตามที่วางแผนไว้ถูกแล้ว (ฟอรัมข้างบนก็ชี้แคช/build เก่าเป็นสาเหตุรองของหน้าขาวจริง) |
| AI แชตรุ่นฟรีทำเช็กลิสต์แบบนี้ได้ | ✅ ถูก | เป็นงานตอบเป็นตัวหนังสือพื้นฐาน รุ่นฟรีทั้ง 3 เจ้าทำได้ ไม่ต้องอัปไฟล์ [OpenAI: ChatGPT Free Tier FAQ](https://help.openai.com/en/articles/9275245-using-chatgpt-free-tier-faq), [Google: Gemini limits](https://support.google.com/gemini/answer/16275805), [Claude: free usage](https://support.claude.com/en/articles/8602283-about-free-claude-usage) · ข้อจำกัด: AI มองไม่เห็นเครื่องหรือเซิร์ฟเวอร์จริง จึงได้แค่ "รายการที่น่าจะต่าง" — คลิปให้คนเช็กเองในขั้น 3 ถูกต้องแล้ว |
| โพสต์อิท 3 "3. เช็กทีละข้อ / ดูค่าจริง 2 ฝั่ง / แล้วค่อยแก้" + ฟอง 3-3 "AI ก็[พลาด]ได้ / เช็กของจริง / ก่อนแก้เสมอ" | ✅ ถูก คำเตือนตรงประเด็น | เป็นวิธีไล่หาสาเหตุแบบเทียบสองฝั่งที่ใช้กันจริง ฟอรัมที่อ้างข้างบนแนะนำให้เปิด console ของเบราว์เซอร์ดู error จริงก่อน [Vercel Community](https://community.vercel.com/t/blank-page-after-deploy/28222) · งานวิจัยพบ AI หาจุดพังแม่นราว 49% เท่านั้น และเดาผิดบ่อยเมื่อบั๊กมาจากตั้งค่า/สภาพแวดล้อม [arXiv 2412.03905](https://arxiv.org/html/2412.03905v3) — "AI ก็พลาดได้" ควรเก็บไว้ |
| การ์ด 10:30 → การ์ด 11:40 → ฟอง "12:00 พักเที่ยง" | ✅ สมเหตุสมผล | ราว 1 ชม. 10 นาทีสำหรับประชุม ไล่เช็กลิสต์ ใส่ค่า และ deploy เซิร์ฟเวอร์ทดสอบใหม่ (build ปกติใช้ไม่กี่นาที) เป็นไปได้ และไม่ได้อ้างว่าเร็วกว่าปกติกี่เท่า · อีก 20 นาทีพักเที่ยงก็สมเหตุสมผล · ทุกฉากตั้ง `"time": "day"` ตรงกับเวลาในการ์ด |
| การ์ดแชต "ว่างไหม" · "อืม ใช้ได้" · การ์ด "น้องเมย์: ส่งงานแล้วค่า" · หัวหน้าเคน น้องเมย์ พี่บีม | ✅ เรื่องแต่ง (ไม่ได้อ้างเป็นเรื่องจริง) | – |
| คำอังกฤษบนจอ: error, env, OS, AI | ✅ ใช้ถูกความหมาย | – |

- ต้องแก้: การ์ด notif ฉาก 3 (`scenes[2].cards[3].text` ใน `plan.json` + แถว 27.2 วิ ในตาราง (ก) ของ `02-script.md`) ไม่มีเสียงพากย์ จึงแก้แค่ `text`
  - เดิม: "11:40 · ใส่ค่าครบ เซิร์ฟเวอร์ทดสอบผ่านแล้ว"
  - ใหม่: **"11:40 · ใส่ค่า+deploy ใหม่ ผ่านแล้ว"** (สั้นกว่าเดิม เป็นการ์ดบรรทัดเดียวเหมือนเดิม)
  - ถ้าอยากคำว่า "เซิร์ฟเวอร์ทดสอบ" ไว้: "11:40 · ใส่ค่า+deploy ใหม่ เซิร์ฟเวอร์ทดสอบผ่าน" (ยาวกว่าเดิมนิดหน่อย ให้ผู้กำกับภาพเช็กว่าการ์ดไม่ล้น)
- (ไม่บังคับ) ถ้ามีเวลาเหลือ ใส่ "deploy ใหม่" ในเสียงพากย์ฟอง 3-2 ด้วยก็ได้ แต่การ์ดอย่างเดียวพอแล้ว

### สิ่งที่ต้องอยู่ในพรอมต์ที่จะแจกคนเมนต์ "เช็ก" (ต้องมีครบก่อนโพสต์)

1. **ส่งแค่ "ชื่อตัวแปร" ไม่ส่ง "ค่า"** (เช่น ส่ง `VITE_API_URL=<มี>` / `<ไม่มี>`) และอย่าวางไฟล์ `.env` ทั้งไฟล์
2. **ก่อนวาง error/log:** ลบหรือแทนด้วย `<REDACTED>` — รหัสผ่าน, API key, โทเคน (Bearer / session / JWT / cookie), connection string ฐานข้อมูล, URL/IP/ชื่อเซิร์ฟเวอร์ภายใน, ข้อมูลลูกค้า
3. **เช็กกฎบริษัทก่อน** ว่าอนุญาตให้วางโค้ด/error ลง AI ภายนอกไหม ถ้าบริษัทมี AI แบบองค์กรให้ใช้ตัวนั้น
4. **ปิดการเอาแชตไปฝึก AI** (ChatGPT: Settings > Data controls หรือ Temporary Chat · Claude: Settings > Privacy · Gemini: ปิด Keep Activity) และบอกตรง ๆ ว่าปิดแล้วข้อมูลยังถูกเก็บช่วงหนึ่ง จึงยังต้องลบของลับอยู่ดี
5. **ข้อมูลที่ต้องบอก AI:** อาการ (เช่น หน้าขาว), error จาก console ของเบราว์เซอร์, เครื่องไหนผ่าน/พัง, ใช้เฟรมเวิร์กอะไร
6. **ให้ AI ตอบเป็น "สิ่งที่น่าจะต่าง เรียงจากน่าจะที่สุด"** พร้อมวิธีเช็กแต่ละข้อ ครอบคลุม: เวอร์ชัน Node/ไลบรารี, ไฟล์ lock, ตัวแปร env (ชื่อครบไหม ขึ้นต้นถูกไหม เช่น `VITE_` / `REACT_APP_` / `NEXT_PUBLIC_`), ข้อมูล/ฐานข้อมูล, ตัวพิมพ์เล็กใหญ่ของชื่อไฟล์, แคช/build เก่า, สิทธิ์/เครือข่าย, OS
7. **บอกเรื่อง build:** ตัวแปรของเว็บหน้าบ้านหลายระบบถูกฝังตอน build — ใส่ค่าแล้ว **ต้อง build/deploy ใหม่** และต้องใส่ค่าในขั้นตอน build ไม่ใช่แค่ตอนรัน
8. **เตือนว่าตัวแปรหน้าบ้าน (`VITE_` ฯลฯ) ใครก็เปิดดูได้ในไฟล์เว็บ** ห้ามใส่ค่าลับในตัวแปรพวกนี้
9. **เช็กค่าจริงสองฝั่งเองก่อนแก้** แก้ทีละอย่างแล้วทดสอบซ้ำ
10. ห้ามพูดว่า "AI หาเจอทุกกรณี" หรือ "ใช้ได้กับทุกเจ้า 100%"

### ความเสี่ยงลิขสิทธิ์/ความอ่อนไหว

- **ลิขสิทธิ์/แบรนด์:** ไม่มีปัญหา — ข้อความบนจอและใน `plan.json` ไม่มีชื่อแบรนด์ (ใช้ "แชตทีม", "เซิร์ฟเวอร์ทดสอบ", "AI") ไม่มีฉากซีรีส์ ไม่มีภาพ AI ของบุคคลจริง (ใช้หัวไดคัทเจ้าของช่อง) · ข้อควรระวังให้ผู้กำกับภาพ: หน้าจอ `monitor: "error"` / `"code"` และการ์ด "แชตทีม" ต้องไม่ลอกหน้าตา โลโก้ สีประจำของ VS Code, Chrome DevTools, Slack, LINE, GitHub, Vercel, ChatGPT, Claude, Gemini · หน้า error บนจอห้ามโชว์คีย์/URL ที่ดูเหมือนของจริง
- **นโยบายบริษัท/ข้อมูลรั่ว:** ความเสี่ยงต่ำถึงกลาง จัดการแล้วบนจอ เหลือแค่ต้องมีพรอมต์ครบ + แนะนำใส่ "เช็กกฎบริษัทก่อนใช้ AI" ในแคปชัน
- **ตัวละครพี่บีม (หนุ่มใจสาว):** ความเสี่ยงต่ำ — มุกคือ "ประโยคในตำนาน" ไม่ได้เอาเพศมาเป็นตัวตลก · น้องเมย์ (จูเนียร์) โดนแซวแบบเบา ๆ และตัวเอกบอก "ไม่เป็นไร" ไม่ได้ดูถูกจูเนียร์ — โอเค
- **การเมือง/ศาสนา/ระหว่างประเทศ:** ไม่มี

### แหล่งอ้างอิง

- [React: Error Boundaries](https://legacy.reactjs.org/docs/error-boundaries.html)
- [React blog: Error Handling in React 16](https://reactjs.org/blog/2017/07/26/error-handling-in-react-16.html)
- [Mozilla Bugzilla 1589265](https://bugzilla.mozilla.org/show_bug.cgi?id=1589265)
- [Vite: Env Variables and Modes](https://vitejs.dev/guide/env-and-mode)
- [Create React App: Adding Custom Environment Variables](https://create-react-app.dev/docs/adding-custom-environment-variables)
- [Next.js: Environment Variables](https://nextjs.org/docs/pages/guides/environment-variables)
- [The Twelve-Factor App: Config](https://12factor.net/config)
- [Vercel Community: Blank page after deploy](https://community.vercel.com/t/blank-page-after-deploy/28222)
- [Netlify Answers: Vite React build is blank](https://answers.netlify.com/t/vite-react-build-is-blank/144573)
- [Railway: import.meta.env undefined](https://station.railway.com/questions/vite-app-import-meta-env-vite-apu-url-i-93f87706)
- [Microsoft Q&A: Azure Static Web Apps Vite env](https://learn.microsoft.com/en-us/answers/questions/2263284/ive-tried-everything-why-wont-my-azure-static-web)
- [GitGuardian: State of Secrets Sprawl 2025](https://blog.gitguardian.com/the-state-of-secrets-sprawl-2025/)
- [The Hacker News: State of Secrets Sprawl 2026](https://thehackernews.com/2026/03/the-state-of-secrets-sprawl-2026-9.html)
- [OpenAI: Data Controls FAQ](https://help.openai.com/en/articles/7730893-data-controls-faq)
- [OpenAI: ChatGPT Free Tier FAQ](https://help.openai.com/en/articles/9275245-using-chatgpt-free-tier-faq)
- [Anthropic: Updates to our consumer terms](https://www.anthropic.com/news/updates-to-our-consumer-terms)
- [Google: Gemini Apps Privacy Hub](https://support.google.com/gemini/answer/13594961)
- [Google: Gemini Apps limits](https://support.google.com/gemini/answer/16275805)
- [Claude Help: About free Claude usage](https://support.claude.com/en/articles/8602283-about-free-claude-usage)
- [Bloomberg: Samsung bans ChatGPT after leak](https://www.bloomberg.com/news/articles/2023-05-02/samsung-bans-chatgpt-and-other-generative-ai-use-by-staff-after-leak)
- [arXiv 2412.03905: LLM bug localization](https://arxiv.org/html/2412.03905v3)
- [Coding Horror: Works on My Machine Certification](https://blog.codinghorror.com/the-works-on-my-machine-certification-program/)

หมายเหตุ: เว็บ vite.dev, create-react-app.dev, react.dev เปิดตรงจากเครื่องนี้ไม่ได้ (ไม่อยู่ในรายการเว็บที่อนุญาต) เนื้อหาของหน้าเหล่านี้ยืนยันจากผลค้นหาที่อ้างหน้าเดียวกัน ส่วนแหล่งของ OpenAI/Anthropic/Google/Samsung ใช้ผลที่ตรวจไว้แล้วใน W49 (`clip-office-ken/03-factcheck.md`)
