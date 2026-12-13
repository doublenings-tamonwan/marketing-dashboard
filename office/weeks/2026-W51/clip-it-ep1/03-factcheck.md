# ผลตรวจข้อเท็จจริง — ไอทีไม่ได้มีแค่ Dev EP.1 "แอป 1 ตัว ใช้กี่ตำแหน่ง?"

ตรวจเมื่อ: 13 ธ.ค. 2026 · ตรวจทั้ง `02-script.md` และ `plan.json` (text / say / note / การ์ด) + ปก แคปชัน คอมเมนต์ปักหมุด

## คลิป EP.1: แอป 1 ตัว ใช้กี่ตำแหน่ง? — ⚠️ ผ่านถ้าแก้ (ต้องแก้ 1 จุด: การ์ด "แผน 8 สัปดาห์ · ใช้ 5 ตำแหน่ง")

| ประโยค | ผล | หลักฐาน / แหล่ง |
|---|---|---|
| (ฉ1) PO "ทำสั่งข้าวก่อน จ่ายเงินไว้รอบหน้า" + โพสต์อิท "PO เลือกลำดับ" | ✅ ถูก | Scrum Guide 2020: PO "accountable for maximizing the value of the product" และหน้าที่จัดการ Product Backlog รวมถึง "Ordering Product Backlog items" — [Scrum Guide 2020](https://www.scrumguides.org/scrum-guide.html) · [Scrum.org: What is a Product Owner](https://www.scrum.org/resources/what-is-a-product-owner) |
| (ฉ2) BA "สั่งได้ถึงกี่โมงคะ แล้วถ้ายกเลิกล่ะ" + "BA ถามให้ชัด" | ✅ ถูก | BABOK v3: business analysis = "enabling change ... by defining needs and recommending solutions"; หมวด Elicitation and Collaboration = ดึงข้อมูลจากผู้เกี่ยวข้องและยืนยันความเข้าใจร่วมกัน — [IIBA chapter: What is Business Analysis](https://bluegrass.iiba.org/page/what-is-business-analysis) · [IIBA task cards: Elicitation and Collaboration](https://www.iiba.org/contentassets/05fff37ba2b84f86887dc3f876085547/all-task-cards-elicitation-and-collaboration.pdf) |
| (ฉ3) SA "ต้องมีระบบรับออร์เดอร์ส่งเข้าครัว เดี๋ยววาดให้ดู" + "SA ออกแบบระบบ" | ✅ ถูก | BLS: systems analyst ใช้ data modeling ออกแบบระบบ ดูขั้นตอนและการไหลของข้อมูล เชื่อมธุรกิจกับไอที (ตรงกับ "วาดให้ดู") — [BLS OOH: Computer Systems Analysts](https://www.bls.gov/ooh/computer-and-information-technology/computer-systems-analysts.htm) · [O*NET 15-1211.00](https://www.onetonline.org/link/summary/15-1211.00) |
| (ฉ4) PM "ดูเวลา / คน งบ ความเสี่ยง" | ✅ ถูก | PMI: PM คือ "person assigned by the performing organization to lead the team that is responsible for achieving the project objectives"; PMBOK 6 มีหมวด Scope, Schedule, Cost, Resource, Risk, Communications ฯลฯ — [Wikipedia: PMBOK](https://en.wikipedia.com/wiki/PMBOK) · [Visual Paradigm: PMBOK 6 knowledge areas](https://www.visual-paradigm.com/guide/pmbok/pmbok-6-10-knowledge-areas-and-49-processes) · [Wikipedia: Project manager](https://Www.Wikipedia.org/wiki/Project_leader) |
| (ฉ5) "Dev ลงมือเขียน" | ✅ ถูก (แบบย่อ) | ความหมายทั่วไปของ software developer ถูกต้อง หมายเหตุ: ใน Scrum Guide 2020 "Developers" กว้างกว่านั้น คือทุกคนในทีมที่ "committed to creating any aspect of a usable Increment" (รวมเทสเตอร์ ดีไซเนอร์) แต่คลิปไม่ได้อ้าง Scrum จึงไม่ผิด — [Scrum Guide 2020](https://www.scrumguides.org/scrum-guide.html) |
| (ฉ6) คำแปล เจ้าของผลิตภัณฑ์ / นักวิเคราะห์ธุรกิจ / นักวิเคราะห์ระบบ / ผู้จัดการโปรเจกต์ / นักพัฒนา | ✅ ถูก | ตรงความหมายของตำแหน่งภาษาอังกฤษ "ผู้จัดการโปรเจกต์" เป็นภาษาพูด (ภาษาทางการคือ "ผู้จัดการโครงการ") ใช้ได้กับช่องแนวนี้ |
| (ฉ7) "แต่ละที่แบ่งงานไม่เหมือนกันนะ" (ฟองฉาก 4) + แคปชัน "แต่ละบริษัทแบ่งงานไม่เหมือนกันนะ บางที่คนเดียวทำหลายหน้าที่" | ✅ ถูก | แหล่งต่างประเทศยืนยันว่าตำแหน่งเหล่านี้ทับซ้อนกันได้ ชื่อตำแหน่งต่างกันไปในแต่ละองค์กร ทีมเล็กอาจมีคนเดียวทำหลายหน้าที่ — [Aha!: product vs project vs program manager](https://www.aha.io/blog/the-product-vs-project-vs-program-manager-role-confusion) · [Scrum.org: PO "may vary widely across organizations"](https://www.scrum.org/resources/what-is-a-product-owner) · ประโยคนี้อยู่ในแคปชันแล้ว ✅ |
| (ฉ8) การ์ดแจ้งเตือน "แผน 8 สัปดาห์ · ใช้ 5 ตำแหน่ง" | ⚠️ ไม่แน่ชัด | ไม่มีแหล่งไหนบอกว่าแอปแบบนี้ใช้ 8 สัปดาห์/5 ตำแหน่ง (เป็นตัวเลขแต่ง) ปัญหาคือการ์ดนี้ขึ้นต่อจากฮุก "ใช้กี่ตำแหน่งกันแน่" คนที่ดูผ่าน ๆ จะเข้าใจว่า "คำตอบคือ 5 ตำแหน่ง" เป็นข้อเท็จจริงทั่วไป → **ต้องแก้** ให้ระบุว่าเป็นแผนของทีมในเรื่อง |
| ฮุก "แอป 1 ตัว ใช้กี่ตำแหน่งกันแน่" | ✅ ผ่าน | เป็นคำถาม ไม่ได้อ้างตัวเลข |
| มุก "ทำได้ค่ะ แต่… เสร็จปีหน้านะคะ" | ✅ ผ่าน | พูดเกินจริงเพื่อเป็นมุก บอกชัดว่าเป็นเรื่องเวลา/ปริมาณงาน ไม่ได้ดูถูกอาชีพ Dev |
| ปก pill "PO · BA · SA · PM · Dev" / แคปชัน / คอมเมนต์ปักหมุด (ชื่อเต็ม + คำแปล) | ✅ ถูก | ชื่อเต็มถูกต้อง (ดูข้อแนะนำ SA/PM ด้านล่าง ไม่บังคับ) |
| ฉาก/แอป/บริษัท "แอปสั่งข้าวในออฟฟิศ" | ✅ ผ่าน | สมมติ ไม่มีชื่อ/โลโก้จริง การ์ดแชตใช้ "แชตทีม" ไม่ใช่ชื่อแอปจริง |

- ต้องแก้ (บังคับ 1 จุด) — การ์ดแจ้งเตือนฉาก 3 (`plan.json` scenes[2].cards[0].text และตาราง (ก) แถว 14.0 วิ):
  "แผน 8 สัปดาห์ · ใช้ 5 ตำแหน่ง" → **"ทีมนี้: 8 สัปดาห์ · 5 ตำแหน่ง"**
  (การ์ด notif ขึ้นบรรทัดเดียว (โค้ดไม่ตัดบรรทัด) ข้อความใหม่ยาว 27 ตัว สั้นกว่าเดิม (29 ตัว) จึงไม่ล้นกว่าเดิม · ถ้าต้องการ ≤ 22 ตัวจริง ๆ ใช้ **"แผนทีมนี้: 8 สัปดาห์"** (20 ตัว) แล้วตัด "5 ตำแหน่ง" ออก เพราะตัวละครทั้ง 5 คนก็อยู่ในคลิปอยู่แล้ว)
- ข้อแนะนำ (ไม่บังคับ):
  - คอมเมนต์ปักหมุด "SA = System Analyst" → "SA = System Analyst (นักวิเคราะห์ระบบ)" ใช้ได้ตามที่คนไทยเรียกกันในประกาศงาน ชื่อสากลคือ "Systems Analyst" ถ้ามีคนแย้งในคอมเมนต์ ตอบได้ว่าเรียกได้ทั้งสองแบบ (บางที่ SA = Solution Architect ด้วย)
  - "PM" ในบางบริษัทหมายถึง Product Manager ด้วย ซึ่ง EP.2 จะตอบเรื่องนี้ ถ้าอยากกันคอมเมนต์แย้ง ให้ต่อท้ายคอมเมนต์ปักหมุดว่า "(บางบริษัท PM = Product Manager นะ)"
- ความเสี่ยงลิขสิทธิ์/ความอ่อนไหว: ไม่มี ไม่ใช้ฉาก/เพลง/โปสเตอร์จากซีรีส์ ไม่มีแบรนด์จริง ภาพเป็นการ์ตูน iso + หัวไดคัทของเจ้าของช่องเอง ไม่ใช่ภาพ AI ของบุคคลจริง ไม่มีประเด็นการเมืองหรือศาสนา เปิดป้าย "เนื้อหาสร้างด้วย AI" แล้ว

หมายเหตุวิธีตรวจ: เว็บ scrumguides.org และ bls.gov เปิดตรงจากเครื่องนี้ไม่ได้ (ระบบไม่อนุญาตโดเมน) จึงยืนยันข้อความจากผลค้นหาที่อ้างข้อความต้นฉบับ และจากหน้าของ Scrum.org/IIBA ข้อความที่อ้างตรงกันทุกแหล่ง
