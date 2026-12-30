"use strict";

(() => {
    const root = document.documentElement;
    const textTranslations = {
        // Navigation & global
        "Skip to content": "Asosiy mazmunga o'tish",
        "Main navigation": "Asosiy navigatsiya",
        "Footer navigation": "Sayt navigatsiyasi",
        "AUREN home": "AUREN bosh sahifasi",
        "Open menu": "Menyuni ochish",
        "Close menu": "Menyuni yopish",
        "Home": "Bosh sahifa",
        "Services": "Xizmatlar",
        "Work": "Ishlar",
        "About": "Biz haqimizda",
        "Contact": "Aloqa",
        "Start a Project": "Loyihani boshlash",
        "Select language": "Tilni tanlang",
        "Switch language to Uzbek": "Tilni o'zbekchaga almashtirish",
        "Switch language to English": "Tilni inglizchaga almashtirish",
        "Switch to light theme": "Yorug' mavzuga o'tish",
        "Switch to dark theme": "Qorong'i mavzuga o'tish",
        "Back to top": "Yuqoriga qaytish",
        "All Projects": "Barcha loyihalar",

        // Hero
        "AUREN — CREATIVE TECHNOLOGIES": "AUREN — CREATIVE TECHNOLOGIES",
        "WE SHAPE": "BIZ YARATAMIZ",
        "WHAT'S NEXT.": "KELAJAKNI.",
        "We design and engineer digital experiences that help ambitious businesses move forward.":
            "Biz ambitsiyali bizneslarni oldinga olib boradigan raqamli tajribalarni loyihalaymiz va ishlab chiqamiz.",
        "Explore Our Work": "Ishlarimizni ko'ring",
        "Disciplines": "Yo'nalishlar",
        "Strategy · Design · Engineering": "Strategiya · Dizayn · Injiniring",
        "Status": "Holat",
        "Open for new projects": "Yangi loyihalar uchun ochiq",
        "DESIGN · ENGINEERING · INNOVATION": "DIZAYN · INJINIRING · INNOVATSIYA",
        "EST. FOR WHAT'S NEXT": "KELAJAK UCHUN",
        "Design": "Dizayn",
        "Engineering": "Injiniring",
        "Innovation": "Innovatsiya",
        "Scroll to discover": "Batafsil ko'rish uchun aylantiring",
        "Design, engineering and innovation": "Dizayn, injiniring va innovatsiya",
        "✦ DESIGN": "✦ DIZAYN",
        "✦ ENGINEERING": "✦ INJINIRING",
        "✦ INNOVATION": "✦ INNOVATSIYA",
        "✦ DIGITAL EXPERIENCES": "✦ RAQAMLI TAJRIBALAR",
        "✦ AI SOLUTIONS": "✦ AI YECHIMLARI",

        // About
        "01 / About AUREN": "01 / AUREN HAQIDA",
        "We turn ambitious ideas into": "Biz ambitsiyali g'oyalarni",
        "meaningful digital experiences.": "mazmunli raqamli tajribalarga aylantiramiz.",
        "AUREN is a premium technology and digital creation company, combining creative thinking with engineering excellence.":
            "AUREN — kreativ fikrlash va injiniring mukammalligini birlashtirgan premium texnologiya va raqamli yaratish kompaniyasi.",
        "AUREN transforms ambitious ideas into meaningful digital experiences through design, engineering and innovation. We build premium business websites, e-commerce platforms, restaurant and hospitality sites, corporate digital platforms, custom Django applications, backend systems, AI-powered solutions and modern web applications.":
            "AUREN dizayn, injiniring va innovatsiya orqali ambitsiyali g'oyalarni mazmunli raqamli tajribalarga aylantiradi. Biz premium biznes saytlar, elektron savdo platformalari, restoran va mehmondorchilik saytlari, korporativ raqamli platformalar, maxsus Django ilovalari, backend tizimlari, AI yechimlari va zamonaviy veb-ilovalar yaratamiz.",
        "Explore our work": "Ishlarimiz bilan tanishing",
        "Creative thinking": "Kreativ fikrlash",
        "Editorial design, clear brand expression and interfaces shaped with intent, not assembled from templates.":
            "Tahririy dizayn, aniq brend ifodasi va shablonlardan yig'ilmagan, maqsad bilan yaratilgan interfeyslar.",
        "Engineering excellence": "Injiniring mukammalligi",
        "Production-grade Django backends, secure data and clean code built to scale with your business.":
            "Biznesingiz bilan o'sadigan professional Django backendlar, xavfsiz ma'lumotlar va toza kod.",
        "Intelligent innovation": "Aqlli innovatsiya",
        "AI-powered features and modern web technology applied where they create real, measurable value.":
            "Haqiqiy, o'lchanadigan qiymat yaratadigan joylarda qo'llanilgan AI funksiyalari va zamonaviy veb texnologiyalar.",
        "Enduring partnership": "Uzoq muddatli hamkorlik",
        "Direct collaboration, honest timelines and digital products designed to last long after launch.":
            "Bevosita hamkorlik, halol muddatlar va ishga tushirilgandan keyin ham uzoq xizmat qiladigan raqamli mahsulotlar.",

        // Services
        "02 / Services": "02 / XIZMATLAR",
        "Digital capabilities,": "Raqamli imkoniyatlar,",
        "designed around ambition.": "ambitsiyangizga moslashtirilgan.",
        "Every engagement begins with your goals. We shape strategy, design and technology around what your business needs to lead.":
            "Har bir loyiha maqsadlaringizdan boshlanadi. Strategiya, dizayn va texnologiyani biznesingiz yetakchilik qilishi uchun shakllantiramiz.",
        "Premium Business Websites": "Premium biznes veb-saytlari",
        "Corporate websites with executive presence — clear positioning, refined design and fast, reliable performance.":
            "Yuqori darajadagi korporativ veb-saytlar — aniq pozitsiya, nafis dizayn va tezkor, ishonchli ishlash.",
        "E-Commerce Platforms": "Elektron savdo platformalari",
        "Complete online stores with product catalogues, cart, checkout, customer accounts and order management.":
            "Mahsulot katalogi, savat, to'lov, mijoz kabineti va buyurtmalarni boshqarishga ega to'liq onlayn do'konlar.",
        "Restaurant & Hospitality": "Restoran va mehmondorchilik",
        "Atmospheric websites with menus, reservations, room booking engines and a premium sense of place.":
            "Menyu, bron qilish, xonalarni band qilish tizimi va premium muhitga ega saytlar.",
        "Corporate Digital Platforms": "Korporativ raqamli platformalar",
        "Multi-section corporate platforms with portals, client areas, publishing workflows and integrated services.":
            "Portal, mijoz hududlari, nashr jarayonlari va integratsiyalangan xizmatlarga ega ko'p bo'limli platformalar.",
        "Custom Django Applications": "Maxsus Django ilovalari",
        "Tailored Django systems with databases, dashboards, permissions and business logic built for your workflow.":
            "Ma'lumotlar bazasi, panellar, ruxsatlar va biznes jarayoningizga mos mantiqqa ega Django tizimlari.",
        "Backend Systems": "Backend tizimlari",
        "Secure APIs, data architecture, integrations and services that power modern digital products at scale.":
            "Zamonaviy raqamli mahsulotlarni quvvatlaydigan xavfsiz API, ma'lumot arxitekturasi va integratsiyalar.",
        "AI-Powered Solutions": "AI yechimlari",
        "Intelligent assistants, automation and AI features integrated directly into your product and operations.":
            "Mahsulot va faoliyatingizga bevosita integratsiyalangan aqlli yordamchilar, avtomatlashtirish va AI funksiyalari.",
        "Modern Web Applications": "Zamonaviy veb-ilovalar",
        "Interactive web applications with secure authentication, live data and the features your team relies on.":
            "Xavfsiz autentifikatsiya, jonli ma'lumotlar va jamoangizga kerakli funksiyalarga ega interaktiv veb-ilovalar.",
        "Start this project": "Ushbu loyihani boshlash",
        "Premium Business Website": "Premium biznes veb-sayti",
        "E-Commerce Platform": "Elektron savdo platformasi",
        "Restaurant & Hospitality Website": "Restoran va mehmondorchilik sayti",
        "Corporate Digital Platform": "Korporativ raqamli platforma",
        "Custom Django Application": "Maxsus Django ilovasi",
        "Backend System": "Backend tizimi",
        "AI-Powered Solution": "AI yechimi",
        "Modern Web Application": "Zamonaviy veb-ilova",

        // Work
        "03 / Selected Work": "03 / TANLANGAN ISHLAR",
        "Work that shows": "Biz nima qila olishimizni",
        "what we can build.": "ko'rsatadigan ishlar.",
        "Three working digital products you can open right now — a luxury storefront, an Italian restaurant and a hotel booking engine.":
            "Hoziroq ochib ko'rish mumkin bo'lgan uchta ishlaydigan raqamli mahsulot — hashamatli do'kon, italyan restorani va mehmonxona bron tizimi.",
        "View all projects": "Barcha loyihalarni ko'rish",
        "View project": "Loyihani ko'rish",
        "Live demo": "Jonli demo",
        "Technologies used": "Ishlatilgan texnologiyalar",
        "Portfolio in progress": "Portfolio to'ldirilmoqda",
        "Our first case study is on its way.": "Birinchi loyiha tahlilimiz tayyorlanmoqda.",
        "Projects are published here as they are delivered. In the meantime, explore our services or tell us about the project you have in mind.":
            "Loyihalar yetkazilishi bilan shu yerda e'lon qilinadi. Shu bilan birga, xizmatlarimiz bilan tanishing yoki g'oyangiz haqida yozing.",
        "Explore Our Services": "Xizmatlarimizni ko'ring",
        "Browse the full portfolio": "To'liq portfolioni ko'rish",
        "Featured only": "Tanlanganlar",
        "Search": "Qidirish",
        "All work": "Barcha ishlar",
        "No projects match those filters.": "Bu filtrlarga mos loyihalar topilmadi.",
        "No projects have been published yet.": "Hozircha loyihalar e'lon qilinmagan.",
        "Show all projects": "Barcha loyihalarni ko'rsatish",
        "Start a project": "Loyihani boshlash",
        "Your project next": "Keyingi loyiha — sizniki",
        "Have something": "Sizda ham",
        "ambitious in mind?": "ambitsiyali g'oya bormi?",
        "Tell us about your business and the result you want. We will reply with a clear plan, a defined scope and a date.":
            "Biznesingiz va xohlagan natijangiz haqida yozing. Aniq reja, hajm va muddat bilan javob beramiz.",
        "Selected Work": "Tanlangan ishlar",
        "Built to show": "Nima qila olishimizni",
        "what's possible.": "ko'rsatish uchun yaratilgan.",
        "Every project below is a real, working digital product — not a screenshot. Open a live demo, click through the customer journey and see what AUREN can build for you.":
            "Quyidagi har bir loyiha — skrinshot emas, haqiqiy ishlaydigan raqamli mahsulot. Jonli demoni oching va AUREN siz uchun nima yaratishini ko'ring.",

        // Process
        "04 / Our Process": "04 / ISH JARAYONI",
        "From first idea": "Birinchi g'oyadan",
        "to launch.": "ishga tushirishgacha.",
        "A deliberate five-step process keeps every project clear, focused and finished to an international standard.":
            "Besh bosqichli puxta jarayon har bir loyihani aniq, yo'naltirilgan va xalqaro standartda yakunlaydi.",
        "Discovery": "Tanishuv",
        "We learn your business, audience, goals and requirements before anything is designed.":
            "Dizayn boshlanishidan oldin biznesingiz, auditoriyangiz, maqsad va talablaringizni o'rganamiz.",
        "Strategy": "Strategiya",
        "We define the positioning, structure, content and technology that will make the project work.":
            "Loyihani muvaffaqiyatli qiladigan pozitsiya, tuzilma, kontent va texnologiyani belgilaymiz.",
        "We craft a distinctive visual system and interface with a clear hierarchy on every screen size.":
            "Har bir ekranda aniq ierarxiyaga ega o'ziga xos vizual tizim va interfeys yaratamiz.",
        "We build the product with secure, maintainable, production-ready code and real backend functionality.":
            "Mahsulotni xavfsiz, qo'llab-quvvatlanadigan, ishlab chiqarishga tayyor kod va haqiqiy backend bilan quramiz.",
        "Launch": "Ishga tushirish",
        "We test, publish and document everything you need to run and grow the product with confidence.":
            "Sinovdan o'tkazamiz, e'lon qilamiz va mahsulotni ishonch bilan boshqarish uchun hujjatlarni taqdim etamiz.",

        // Testimonials
        "05 / Client Words": "05 / MIJOZLAR FIKRI",
        "What clients": "Mijozlar",
        "say.": "nima deydi.",
        "Reviews published with permission from clients we have worked with.":
            "Biz bilan ishlagan mijozlar ruxsati bilan e'lon qilingan sharhlar.",

        // Contact
        "05 / Start a Project": "05 / LOYIHANI BOSHLASH",
        "Let's shape": "Keling, birga",
        "what's next.": "kelajakni yaratamiz.",
        "Tell us about your business and what you want to build. We will reply with clear next steps, a realistic timeline and a scope that fits.":
            "Biznesingiz va yaratmoqchi bo'lgan loyihangiz haqida yozing. Aniq keyingi qadamlar, real muddat va mos hajm bilan javob beramiz.",
        "Email": "Elektron pochta",
        "Phone": "Telefon",
        "Location": "Manzil",
        "Availability": "Mavjudlik",
        "Telegram": "Telegram",
        "Message AUREN ↗": "AUREN ga yozing ↗",
        "Prefer to explore first? Our AI assistant in the corner can help you choose the right type of project.":
            "Avval tanishib chiqmoqchimisiz? Burchakdagi AI yordamchimiz mos loyiha turini tanlashda yordam beradi.",
        "PROJECT ENQUIRY": "LOYIHA SO'ROVI",
        "Fields marked": "Belgisi",
        "are required.": "bo'lgan maydonlar majburiy.",
        "Your Name": "Ismingiz",
        "Email Address": "Elektron pochta",
        "Phone Number": "Telefon raqami",
        "Select Service": "Xizmatni tanlang",
        "Project Details": "Loyiha tafsilotlari",
        "Enter your name": "Ismingizni kiriting",
        "your@email.com": "sizning@email.com",
        "Choose a service": "Xizmatni tanlang",
        "Tell us about your project, your goals and any references you like...":
            "Loyihangiz, maqsadlaringiz va yoqtirgan namunalaringiz haqida yozing...",
        "Send project enquiry": "Loyiha so'rovini yuborish",
        "Your details are used only to respond to your enquiry. Enquiries are saved securely and sent to our team.":
            "Ma'lumotlaringiz faqat so'rovingizga javob berish uchun ishlatiladi. So'rovlar xavfsiz saqlanadi va jamoamizga yuboriladi.",
        "Sending enquiry…": "So'rov yuborilmoqda…",
        "Sending your enquiry securely.": "So'rovingiz xavfsiz yuborilmoqda.",
        "Please check the required fields and try again.": "Majburiy maydonlarni tekshirib, qayta urinib ko'ring.",
        "We couldn't read the server response. Please try again.": "Server javobini o'qib bo'lmadi. Qayta urinib ko'ring.",
        "Your enquiry could not be sent. Please try again.": "So'rovingizni yuborib bo'lmadi. Qayta urinib ko'ring.",
        "The form changed after a previous attempt. Please submit it again.": "Oldingi urinishdan keyin shakl ma'lumotlari o'zgardi. Iltimos, qayta yuboring.",
        "Thank you — your enquiry has been received.": "Rahmat — so'rovingiz qabul qilindi.",
        "We couldn't send your enquiry. Please try again.": "So'rovingizni yuborib bo'lmadi. Qayta urinib ko'ring.",

        // Footer
        "We shape what's next. Design, engineering and innovation for ambitious businesses.":
            "Biz kelajakni yaratamiz. Ambitsiyali bizneslar uchun dizayn, injiniring va innovatsiya.",
        "Message us on Telegram": "Telegram orqali yozing",
        "Navigate": "Navigatsiya",
        "Business Websites": "Biznes veb-saytlari",
        "Restaurant & Hospitality": "Restoran va mehmondorchilik",
        "Corporate Platforms": "Korporativ platformalar",
        "AUREN CREATIVE TECHNOLOGIES. All rights reserved.": "AUREN CREATIVE TECHNOLOGIES. Barcha huquqlar himoyalangan.",

        // Case study
        "Breadcrumb": "Navigatsiya yo'li",
        "Start a Similar Project": "Shunga o'xshash loyiha boshlash",
        "Project details": "Loyiha ma'lumotlari",
        "Category": "Toifa",
        "Client": "Mijoz",
        "Completed": "Yakunlangan",
        "Studio": "Studiya",
        "Project overview": "Loyiha haqida",
        "Client requirements": "Mijoz talablari",
        "Our solution": "Bizning yechim",
        "Project screenshots.": "Loyiha rasmlari.",
        "Inside the build": "Loyiha ichida",
        "More work": "Boshqa ishlar",
        "Related": "O'xshash",
        "projects.": "loyihalar.",
        "Contact AUREN": "AUREN bilan bog'lanish",
        "This is a working demo, not a design mockup — orders, reservations and bookings are saved to the demo database.":
            "Bu ishlaydigan demo, dizayn maketi emas — buyurtmalar, bronlar va bandliklar demo bazasiga saqlanadi.",

        // Assistant & UI errors
        "AUREN AI assistant": "AUREN AI yordamchisi",
        "Your intelligent guide for digital projects.": "Raqamli loyihangiz uchun aqlli yordamchi.",
        "Conversation": "Suhbat",
        "Error": "Xatolik",
        "Try again": "Qayta urinib ko'ring",
        "How can I create a website?": "Qanday sayt yaratishim mumkin?",
        "AI and automation solutions": "AI va avtomatlashtirish haqida",
        "Write your message...": "Xabaringizni shu yerga yozing...",
        "Enter to send · Shift+Enter for new line": "Yuborish uchun Enter · Yangi qator uchun Shift+Enter",
        "A guide for your next digital project": "Keyingi raqamli loyihangiz uchun yo'l-yo'riq",
        "Close AUREN AI": "AUREN AI oynasini yopish",
        "Open AUREN AI": "AUREN AI yordamchisini ochish",
        "Suggested questions": "Tavsiya etilgan savollar",
        "Which website is right for me?": "Menga qaysi turdagi sayt mos?",
        "What kind of website is right for my business?": "Biznesim uchun qaysi turdagi sayt mos?",
        "How does the process work?": "Ish jarayoni qanday?",
        "How does your development process work?": "Ishlab chiqish jarayoningiz qanday?",
        "How is pricing decided?": "Narx qanday belgilanadi?",
        "How is project pricing decided?": "Loyiha narxi qanday belgilanadi?",
        "Your message": "Xabaringiz",
        "Write your question…": "Savolingizni yozing…",
        "Send message": "Xabarni yuborish",
        "AI responses may need confirmation. When connected, messages are processed by Google Gemini; avoid sharing sensitive information. For a tailored quote, send a project enquiry.":
            "AI javoblarini aniqlashtirish talab qilinishi mumkin. Ulanganda, xabarlar Google Gemini orqali qayta ishlanadi; maxfiy ma'lumot yubormang. Loyihangizga mos taklif uchun so'rov yuboring.",
        "Hello! I’m AUREN AI. I can help you choose a website type, understand our process, and shape your project brief. Pricing depends on the scope and requirements.":
            "Assalomu alaykum! Men AUREN AI yordamchisiman. Sayt turini tanlash, ish jarayonini tushunish va loyiha talablarini shakllantirishda yordam beraman. Narx loyiha ko'lami va talablariga bog'liq.",
        "AUREN AI isn't ready yet. You can still send your project enquiry using the contact form.":
            "AUREN AI hozircha tayyor emas. Loyihangiz bo'yicha so'rovni aloqa shakli orqali yuborishingiz mumkin.",
        "Please enter a message before sending.": "Yuborishdan oldin xabar kiriting.",
        "Messages must be 1,000 characters or fewer.": "Xabar 1 000 belgidan oshmasligi kerak.",
        "Too many messages in a short time. Please wait a moment and try again.":
            "Qisqa vaqt ichida juda ko'p xabar yuborildi. Biroz kutib, qayta urinib ko'ring.",
        "The assistant took too long to respond. Please try again.": "Yordamchi javob berishga ulgurmadi. Qayta urinib ko'ring.",
        "The assistant is temporarily unavailable. Please try again later.":
            "Yordamchi vaqtincha ishlamayapti. Keyinroq qayta urinib ko'ring.",
        "We couldn't reach the assistant. Please check your connection and try again.":
            "Yordamchiga ulanib bo'lmadi. Internet aloqangizni tekshirib, qayta urinib ko'ring.",
        "You": "Siz",
        "Typing": "Yozmoqda",

        // Navigation and footer additions
        "Projects": "Loyihalar",
        "Process": "Jarayon",
        "Pricing": "Narxlar",
        "Solutions": "Yechimlar",
        "Industries": "Sohalar",
        "Start Your Project": "Loyihani boshlash",
        "DIGITAL ENGINEERING": "RAQAMLI MUHANDISLIK",
        "Engineering the digital future for ambitious businesses. We design, build and deliver premium digital ecosystems.":
            "Ambitsiyali bizneslar uchun raqamli kelajakni yaratamiz. Premium raqamli ekotizimlarni loyihalashtiramiz, quramiz va yetkazib beramiz.",
        "Digital Experience & Branding": "Raqamli tajriba va brending",
        "Full-Stack Engineering": "To'liq stack muhandisligi",
        "Enterprise Platforms": "Korxona platformalari",
        "E-Commerce": "Elektron savdo",
        "Artificial Intelligence": "Sun'iy intellekt",
        "Automation & Integrations": "Avtomatlashtirish va integratsiyalar",
        "Data & Business Intelligence": "Ma'lumotlar va biznes tahlili",
        "Infrastructure & Security": "Infratuzilma va xavfsizlik",
        "Privacy Policy": "Maxfiylik siyosati",
        "Terms of Service": "Foydalanish shartlari",
        "Legal": "Huquqiy",
        "AUREN. All rights reserved.": "AUREN. Barcha huquqlar himoyalangan.",

        // Hero
        "AUREN — DIGITAL ENGINEERING": "AUREN — RAQAMLI MUHANDISLIK",
        "Engineering The": "Raqamli kelajakni",
        "Digital Future.": "mukammal muhandislik bilan yaratamiz.",
        "We architect and engineer exceptional digital ecosystems that move businesses forward.":
            "Biznesingizni yangi bosqichga olib chiqadigan mukammal raqamli yechimlarni loyihalashtiramiz va ishlab chiqamiz.",
        "Explore Our Work": "Ishlarimizni ko'rish",
        "ARCHITECTURE · ENGINEERING · INTELLIGENCE": "ARXITEKTURA · MUHANDISLIK · INTELLEKT",
        "ENGINEERED TO DEFINE WHAT COMES NEXT": "KELAJAKNI BELGILASH UCHUN YARATILGAN",
        "Architecture": "Arxitektura",
        "Muhandislik": "Muhandislik",
        "Engineering": "Muhandislik",
        "Intelligence": "Intellekt",
        "Digital engineering, design and intelligence": "Raqamli muhandislik, dizayn va intellekt",
        "✦ DIGITAL ENGINEERING": "✦ RAQAMLI MUHANDISLIK",
        "✦ DESIGN SYSTEMS": "✦ DIZAYN TIZIMLARI",
        "✦ ENTERPRISE PLATFORMS": "✦ KORXONA PLATFORMALARI",
        "✦ ARTIFICIAL INTELLIGENCE": "✦ SUN'IY INTELLEKT",
        "✦ AUTOMATION": "✦ AVTOMATLASHTIRISH",

        // About (updated)
        "Engineering Beyond": "Kutilganidan ham",
        "Expectations.": "yuqori darajadagi muhandislik.",
        "AUREN is a digital engineering company specializing in custom platforms, premium interfaces, intelligent automation and business-focused software development.":
            "AUREN — maxsus platformalar, premium interfeyslar, aqlli avtomatlashtirish va biznesga yo'naltirilgan dasturiy ta'minot ishlab chiqishga ixtisoslashgan raqamli muhandislik kompaniyasi.",
        "We combine strategic thinking with careful architecture and reliable implementation. Every project is built for performance, security and long-term technical value — from the first interface decision to the final production deployment.":
            "Biz strategik fikrlashni puxta arxitektura va ishonchli amalga oshirish bilan birlashtiramiz. Har bir loyiha birinchi interfeys qaroridan yakuniy ishlab chiqarish joylashtirilishigacha ishlash unumdorligi, xavfsizlik va uzoq muddatli texnik qiymat uchun quriladi.",
        "Engineering quality": "Muhandislik sifati",
        "Thoughtful architecture, clean code and reliable delivery on secure, maintainable foundations.":
            "Puxta arxitektura, toza kod va xavfsiz, qo'llab-quvvatlanadigan asoslarda ishonchli yetkazib berish.",
        "We understand the business goal first, then shape the scope, structure and technology around it.":
            "Avval biznes maqsadini tushunamiz, keyin hajm, tuzilma va texnologiyani shunga moslashtiramiz.",
        "Premium digital experience": "Premium raqamli tajriba",
        "Distinctive interfaces, clear hierarchy and deliberate interaction across every screen size.":
            "O'ziga xos interfeyslar, aniq ierarxiya va har bir ekran o'lchamida puxta o'ylangan interaksiya.",
        "Long-term technical value": "Uzoq muddatli texnik qiymat",
        "Documented, maintainable systems designed to grow with your business after launch.":
            "Ishga tushirilgandan keyin biznesingiz bilan o'sish uchun mo'ljallangan, hujjatlashtirilgan va qo'llab-quvvatlanadigan tizimlar.",

        // Services (updated)
        "engineered end to end.": "to'liq muhandislik bilan yaratilgan.",
        "From the first interface to the production infrastructure — nine connected disciplines that let us deliver a complete digital product.":
            "Birinchi interfeysdan ishlab chiqarish infratuzilmasigacha — to'liq raqamli mahsulotni yetkazib berishga imkon beruvchi to'qqizta bog'liq yo'nalish.",
        "Full-Stack Engineering": "To'liq stack muhandisligi",
        "Enterprise Business Platforms": "Korxona biznes platformalari",
        "E-Commerce & Digital Commerce": "Elektron savdo va raqamli tijorat",
        "Data & Business Intelligence": "Ma'lumotlar va biznes tahlili",
        "Mobile Applications": "Mobil ilovalar",
        "Research-led UI/UX, corporate websites, landing pages, visual identity and design systems.":
            "Tadqiqotga asoslangan UI/UX, korporativ saytlar, landing sahifalar, vizual identitet va dizayn tizimlari.",
        "Django backends, modern frontends, APIs, databases and authentication built for production.":
            "Ishlab chiqarish uchun Django backendlar, zamonaviy frontendlar, API, ma'lumotlar bazalari va autentifikatsiya.",
        "Custom portals, ERP, CRM and internal systems that structure real business operations.":
            "Haqiqiy biznes jarayonlarini tartibga soluvchi maxsus portallar, ERP, CRM va ichki tizimlar.",
        "Complete online stores with catalogues, inventory, payments, accounts and analytics.":
            "Katalog, inventar, to'lovlar, hisoblar va tahlillarga ega to'liq onlayn do'konlar.",
        "Assistants, intelligent search, recommendations and AI workflows inside your product.":
            "Mahsulotingiz ichida yordamchilar, aqlli qidiruv, tavsiyalar va AI jarayonlari.",
        "Telegram bots, payment gateways, CRM connections and automated business notifications.":
            "Telegram botlar, to'lov shlyuzlari, CRM ulanishlari va avtomatik biznes xabarnomalari.",
        "Dashboards, KPIs and reports that turn operational data into clear decisions.":
            "Operatsion ma'lumotlarni aniq qarorlarga aylantiruvchi panellar, KPI va hisobotlar.",
        "Cloud deployment, hardening, backups, monitoring and reliable production operation.":
            "Bulutli joylashtirish, xavfsizlikni mustahkamlash, zaxira nusxalar, monitoring va ishonchli ishlash.",
        "Android, iOS and cross-platform apps connected to your backend and business systems.":
            "Backend va biznes tizimlaringizga ulangan Android, iOS va kross-platforma ilovalari.",
        "View capabilities": "Imkoniyatlarni ko'rish",

        // Service capabilities
        "Custom UI/UX Research": "Maxsus UI/UX tadqiqot",
        "Professional UI/UX Design": "Professional UI/UX dizayn",
        "Corporate Website Design": "Korporativ veb-sayt dizayni",
        "Landing Page Development": "Landing sahifa ishlab chiqish",
        "Digital Brand Identity": "Raqamli brend identiteti",
        "Logo Design": "Logotip dizayni",
        "Visual Identity Systems": "Vizual identitet tizimlari",
        "Design Systems": "Dizayn tizimlari",
        "Design Strategy": "Dizayn strategiyasi",
        "Motion Design": "Harakat dizayni",
        "Interactive Web Experiences": "Interaktiv veb-tajribalar",
        "3D Visual Experiences": "3D vizual tajribalar",
        "Responsive Design": "Moslashuvchan dizayn",
        "Accessibility Optimization": "Qulaylik optimizatsiyasi",
        "Django Development": "Django ishlab chiqish",
        "Custom Backend Development": "Maxsus backend ishlab chiqish",
        "Modern Frontend Engineering": "Zamonaviy frontend muhandisligi",
        "REST API Development": "REST API ishlab chiqish",
        "Database Architecture": "Ma'lumotlar bazasi arxitekturasi",
        "PostgreSQL Integration": "PostgreSQL integratsiyasi",
        "Authentication Systems": "Autentifikatsiya tizimlari",
        "Multi-user Platforms": "Ko'p foydalanuvchili platformalar",
        "Role-Based Permissions": "Rolga asoslangan ruxsatlar",
        "Custom Admin Dashboards": "Maxsus admin panellar",
        "Real-time Applications": "Real vaqt ilovalari",
        "WebSocket Integrations": "WebSocket integratsiyalari",
        "Application Architecture": "Ilova arxitekturasi",
        "Performance Engineering": "Ishlash unumdorligi muhandisligi",
        "Automated Testing": "Avtomatlashtirilgan testlar",
        "Custom Enterprise Portals": "Maxsus korxona portallari",
        "Enterprise Resource Planning": "Korxona resurslarini rejalashtirish",
        "Customer Relationship Management": "Mijozlar bilan munosabatlarni boshqarish",
        "Business Management Systems": "Biznesni boshqarish tizimlari",
        "Employee Management": "Xodimlarni boshqarish",
        "Department Management": "Bo'limlarni boshqarish",
        "Multi-branch Management": "Ko'p filialli boshqaruv",
        "Document Management": "Hujjatlar boshqaruvi",
        "Workflow Automation": "Ish jarayonlarini avtomatlashtirish",
        "Approval Systems": "Tasdiqlash tizimlari",
        "Internal Task Management": "Ichki vazifalar boshqaruvi",
        "Operational Reporting": "Operatsion hisobotlar",
        "Custom Online Stores": "Maxsus onlayn do'konlar",
        "Product Catalogs": "Mahsulot kataloglari",
        "Categories and Variants": "Toifalar va variantlar",
        "Inventory Management": "Inventar boshqaruvi",
        "Shopping Cart": "Xarid savati",
        "Checkout Systems": "Buyurtmani rasmiylashtirish tizimlari",
        "Customer Accounts": "Mijoz hisoblari",
        "Online Payments": "Onlayn to'lovlar",
        "Order Management": "Buyurtmalarni boshqarish",
        "Order Tracking": "Buyurtmalarni kuzatish",
        "Promotions": "Aksiyalar",
        "Discount Systems": "Chegirma tizimlari",
        "Wishlist": "Istaklar ro'yxati",
        "Product Reviews": "Mahsulot sharhlari",
        "Delivery Integrations": "Yetkazib berish integratsiyalari",
        "Sales Analytics": "Savdo tahlillari",
        "AI Customer Assistants": "AI mijoz yordamchilari",
        "AI Chatbots": "AI chat-botlar",
        "AI Customer Support": "AI mijoz qo'llab-quvvatlashi",
        "Intelligent Search": "Aqlli qidiruv",
        "AI Recommendation Systems": "AI tavsiya tizimlari",
        "AI Content Workflows": "AI kontent jarayonlari",
        "AI API Integrations": "AI API integratsiyalari",
        "Document Processing": "Hujjatlarni qayta ishlash",
        "Automated Responses": "Avtomatik javoblar",
        "Intelligent Business Tools": "Aqlli biznes vositalari",
        "AI Analytics Assistance": "AI tahlil yordami",
        "AI-powered Workflows": "AI asosidagi jarayonlar",
        "Telegram Bots": "Telegram botlar",
        "Telegram Business Automation": "Telegram biznes avtomatlashtirish",
        "CRM Integrations": "CRM integratsiyalari",
        "Payment Integrations": "To'lov integratsiyalari",
        "Email Automation": "Email avtomatlashtirish",
        "SMS Integrations": "SMS integratsiyalari",
        "REST API Integrations": "REST API integratsiyalari",
        "Webhooks": "Webhooklar",
        "Google Services": "Google xizmatlari",
        "External Business Systems": "Tashqi biznes tizimlari",
        "Automated Notifications": "Avtomatik xabarnomalar",
        "Business Analytics": "Biznes tahlili",
        "Revenue Reports": "Daromad hisobotlari",
        "Customer Analytics": "Mijozlar tahlili",
        "Interactive Dashboards": "Interaktiv panellar",
        "Data Visualization": "Ma'lumotlar vizualizatsiyasi",
        "KPI Monitoring": "KPI monitoringi",
        "Custom Reports": "Maxsus hisobotlar",
        "Excel Export": "Excel eksporti",
        "PDF Export": "PDF eksporti",
        "Marketing Analytics": "Marketing tahlili",
        "Performance Reports": "Ishlash hisobotlari",
        "Cloud Deployment": "Bulutli joylashtirish",
        "VPS Configuration": "VPS konfiguratsiyasi",
        "Database Optimization": "Ma'lumotlar bazasini optimallashtirish",
        "Secure Authentication": "Xavfsiz autentifikatsiya",
        "Access Management": "Kirishni boshqarish",
        "Security Architecture": "Xavfsizlik arxitekturasi",
        "Backup Systems": "Zaxira nusxa tizimlari",
        "Monitoring": "Monitoring",
        "Error Tracking": "Xatolarni kuzatish",
        "Production Configuration": "Ishlab chiqarish konfiguratsiyasi",
        "Performance Optimization": "Unumdorlikni optimallashtirish",
        "Technical Maintenance": "Texnik xizmat ko'rsatish",
        "Android Application Development": "Android ilova ishlab chiqish",
        "iOS Application Development": "iOS ilova ishlab chiqish",
        "Cross-Platform Development": "Kross-platforma ishlab chiqish",
        "Mobile API Integration": "Mobil API integratsiyasi",
        "Push Notifications": "Push xabarnomalar",
        "Customer Applications": "Mijoz ilovalari",
        "Business Applications": "Biznes ilovalari",
        "Mobile Dashboards": "Mobil panellar",
        "Mobile Authentication": "Mobil autentifikatsiya",

        // Solutions
        "03 / Solutions": "03 / YECHIMLAR",
        "Complete platforms,": "Biznes maqsadlariga",
        "built around business goals.": "moslashtirilgan to'liq platformalar.",
        "Each solution combines several disciplines into one coherent system — designed, engineered and deployed by AUREN.":
            "Har bir yechim bir necha yo'nalishni yagona izchil tizimga birlashtiradi — AUREN tomonidan loyihalashtirilgan, ishlab chiqilgan va joylashtirilgan.",
        "Enterprise & CRM / ERP Platforms": "Korxona hamda CRM / ERP platformalari",
        "Portals, client areas, employee and department management, documents, approvals and internal tasks in one secure system.":
            "Portallar, mijoz hududlari, xodim va bo'limlarni boshqarish, hujjatlar, tasdiqlar va ichki vazifalar bitta xavfsiz tizimda.",
        "Custom admin dashboards": "Maxsus admin panellar",
        "Role-based permissions": "Rolga asoslangan ruxsatlar",
        "Workflow automation": "Ish jarayonlarini avtomatlashtirish",
        "Discuss this solution": "Ushbu yechimni muhokama qilish",
        "Stores with product catalogues, variants, live inventory, cart, checkout, payments and customer accounts.":
            "Mahsulot katalogi, variantlar, jonli inventar, savat, to'lov, onlayn to'lovlar va mijoz hisoblariga ega do'konlar.",
        "Online payments": "Onlayn to'lovlar",
        "Order tracking": "Buyurtmalarni kuzatish",
        "Sales analytics": "Savdo tahlillari",
        "AI Assistants & Automation": "AI yordamchilar va avtomatlashtirish",
        "AI customer assistants, intelligent search, Telegram bots and automated notifications connected to your operations.":
            "AI mijoz yordamchilari, aqlli qidiruv, Telegram botlar va faoliyatingizga ulangan avtomatik xabarnomalar.",
        "AI chatbots": "AI chat-botlar",
        "Telegram automation": "Telegram avtomatlashtirish",
        "API and webhook integrations": "API va webhook integratsiyalari",
        "Business Intelligence": "Biznes tahlili",
        "Interactive dashboards, revenue and sales reports, KPI monitoring and export to Excel or PDF.":
            "Interaktiv panellar, daromad va savdo hisobotlari, KPI monitoringi hamda Excel yoki PDF ga eksport.",
        "Data visualization": "Ma'lumotlar vizualizatsiyasi",
        "Performance monitoring": "Ishlash monitoringi",
        "Security & Production Infrastructure": "Xavfsizlik va ishlab chiqarish infratuzilmasi",
        "Cloud deployment, secure authentication, backups, monitoring and maintenance for reliable operation.":
            "Bulutli joylashtirish, xavfsiz autentifikatsiya, zaxira nusxalar, monitoring va ishonchli ishlash uchun texnik xizmat.",
        "VPS and cloud setup": "VPS va bulut sozlash",
        "CI/CD and monitoring": "CI/CD va monitoring",

        // Industries
        "04 / Industries": "04 / SOXALAR",
        "Solutions for": "Sohangiz uchun",
        "your industry.": "yechimlar.",
        "We adapt the same engineering standard to the workflows and expectations of your field.":
            "Bir xil muhandislik standartini sohangizning ish jarayonlari va talablariga moslashtiramiz.",
        "Corporate & Professional Services": "Korporativ va professional xizmatlar",
        "Corporate websites, business platforms, client portals and custom dashboards.":
            "Korporativ saytlar, biznes platformalar, mijoz portallari va maxsus panellar.",
        "Retail & E-commerce": "Chakana savdo va elektron savdo",
        "Online stores, product management, inventory, payments and customer management.":
            "Onlayn do'konlar, mahsulot boshqaruvi, inventar, to'lovlar va mijozlarni boshqarish.",
        "Restaurants & Hospitality": "Restoranlar va mehmondorchilik",
        "Restaurant websites, digital menus, booking systems, hotel websites and hospitality integrations.":
            "Restoran saytlari, raqamli menyular, bron tizimlari, mehmonxona saytlari va mehmondorchilik integratsiyalari.",
        "Finance & Professional Services": "Moliya va professional xizmatlar",
        "Client portals, document workflows, reporting systems and business automation.":
            "Mijoz portallari, hujjat jarayonlari, hisobot tizimlari va biznes avtomatlashtirish.",
        "Education": "Ta'lim",
        "Learning platforms, student portals, course management and education dashboards.":
            "O'quv platformalari, talaba portallari, kurslarni boshqarish va ta'lim panellari.",
        "Healthcare": "Sog'liqni saqlash",
        "Appointment systems, patient portals, clinic websites and management integrations.":
            "Qabul tizimlari, bemor portallari, klinika saytlari va boshqaruv integratsiyalari.",
        "Real Estate": "Ko'chmas mulk",
        "Property portals, property listings, customer inquiries and lead management.":
            "Mulk portallari, e'lonlar, mijoz so'rovlari va lidlarni boshqarish.",
        "Logistics": "Logistika",
        "Delivery platforms, shipment tracking, logistics dashboards and operational automation.":
            "Yetkazib berish platformalari, yuk kuzatuvi, logistika panellari va operatsiyalarni avtomatlashtirish.",

        // Work (updated)
        "Demonstration projects": "Ochib ishlatish mumkin bo'lgan",
        "you can open and use.": "namoyish loyihalari.",
        "Three working digital products built by AUREN as demonstrations — a luxury storefront, an Italian restaurant and a hotel booking engine.":
            "AUREN tomonidan namoyish sifatida yaratilgan uchta ishlaydigan raqamli mahsulot — hashamatli do'kon, italyan restorani va mehmonxona bron tizimi.",
        "Open demo": "Demonni ochish",
        "Total published projects:": "Jami e'lon qilingan loyihalar:",

        // Process (updated)
        "to long-term support.": "uzoq muddatli xizmatgacha.",
        "A deliberate seven-step process keeps every project clear, measured and finished to an international standard.":
            "Yetti bosqichli puxta jarayon har bir loyihani aniq, o'lchanadigan va xalqaro standartda yakunlangan bo'lishini ta'minlaydi.",
        "Understand the client's business, objectives, requirements and challenges.":
            "Mijozning biznesi, maqsadlari, talablari va muammolarini o'rganamiz.",
        "Develop the technical requirements, project architecture and implementation strategy.":
            "Texnik talablar, loyiha arxitekturasi va amalga oshirish strategiyasini ishlab chiqamiz.",
        "Create the UI/UX direction, design system and interface prototypes.":
            "UI/UX yo'nalishi, dizayn tizimi va interfeys prototiplarini yaratamiz.",
        "Build the frontend, backend, database and required integrations.":
            "Frontend, backend, ma'lumotlar bazasi va kerakli integratsiyalarni quramiz.",
        "Quality Assurance": "Sifat nazorati",
        "Perform functional, visual, responsive, performance and security checks.":
            "Funksional, vizual, moslashuvchanlik, unumdorlik va xavfsizlik tekshiruvlarini o'tkazamiz.",
        "Deployment": "Joylashtirish",
        "Deploy the approved product to its production environment.":
            "Tasdiqlangan mahsulotni ishlab chiqarish muhitiga joylashtiramiz.",
        "Support": "Qo'llab-quvvatlash",
        "Provide the agreed technical support and maintenance.":
            "Kelishilgan texnik xizmat va qo'llab-quvvatlashni taqdim etamiz.",

        // Pricing
        "07 / Pricing": "07 / NARXLAR",
        "Transparent packages,": "Shaffof paketlar,",
        "defined by scope.": "hajm bilan belgilanadi.",
        "Prices below are starting points for the described scope. The final price is fixed in a signed technical scope before work begins.":
            "Quyidagi narxlar tavsiflangan hajm uchun boshlang'ich nuqtadir. Yakuniy narx ish boshlanishidan oldin imzolangan texnik hajmda belgilanadi.",
        "For small businesses requiring an essential digital presence.":
            "Asosiy raqamli mavjudotga ega bo'lishi kerak bo'lgan kichik bizneslar uchun.",
        "For companies requiring a more complete professional website.":
            "To'liqroq professional veb-saytga muhtoj kompaniyalar uchun.",
        "For businesses needing advanced functionality.":
            "Ilg'or funksiyalarga muhtoj bizneslar uchun.",
        "For businesses requiring complete custom digital ecosystems.":
            "To'liq maxsus raqamli ekotizimlarga muhtoj bizneslar uchun.",
        "Landing page": "Landing sahifa",
        "Responsive design": "Moslashuvchan dizayn",
        "Basic SEO": "Asosiy SEO",
        "Contact form": "Aloqa formasi",
        "Social links": "Ijtimoiy tarmoq havolalari",
        "Basic hosting configuration": "Asosiy hosting sozlash",
        "Multi-page corporate website": "Ko'p sahifali korporativ veb-sayt",
        "Custom design": "Maxsus dizayn",
        "Django backend where required": "Kerak bo'lganda Django backend",
        "Admin content management": "Admin orqali kontent boshqaruvi",
        "Order or inquiry form": "Buyurtma yoki so'rov formasi",
        "Telegram integration where configured": "Sozlangan taqdirda Telegram integratsiyasi",
        "SEO foundation": "SEO asosi",
        "Advanced UI/UX": "Ilg'or UI/UX",
        "Custom Django backend": "Maxsus Django backend",
        "Expanded admin dashboard": "Kengaytirilgan admin panel",
        "Customer management": "Mijozlarni boshqarish",
        "Order management": "Buyurtmalarni boshqarish",
        "Multilingual functionality": "Ko'p tilli funksionallik",
        "API integrations": "API integratsiyalari",
        "Business reports": "Biznes hisobotlari",
        "Expanded automation": "Kengaytirilgan avtomatlashtirish",
        "Agreed technical support": "Kelishilgan texnik xizmat",
        "Custom enterprise architecture": "Maxsus korxona arxitekturasi",
        "Premium UI/UX": "Premium UI/UX",
        "Advanced full-stack development": "Ilg'or to'liq stack ishlab chiqish",
        "Custom dashboards, CRM and ERP modules": "Maxsus panellar, CRM va ERP modullari",
        "E-commerce, AI assistants and Telegram automation": "Elektron savdo, AI yordamchilar va Telegram avtomatlashtirish",
        "Payment integrations and API ecosystem": "To'lov integratsiyalari va API ekotizimi",
        "Business intelligence and inventory management": "Biznes tahlili va inventar boshqaruvi",
        "Security architecture and monitoring": "Xavfsizlik arxitekturasi va monitoring",
        "Documentation and administrator training": "Hujjatlar va administrator o'qitish",
        "Agreed maintenance and support": "Kelishilgan xizmat va qo'llab-quvvatlash",
        "Modules are selected per project. Not every module is included in the starting price.":
            "Modullar har bir loyiha uchun tanlanadi. Boshlang'ich narxga barcha modullar kirmaydi.",
        "Choose Starter": "Starter ni tanlash",
        "Choose Business": "Business ni tanlash",
        "Choose Professional": "Professional ni tanlash",
        "Discuss Your Enterprise Project": "Enterprise loyihangizni muhokama qilish",
        "Starter — 3,000,000 UZS": "Starter — 3 000 000 UZS",
        "Business — 7,000,000 UZS": "Business — 7 000 000 UZS",
        "Professional — 12,000,000 UZS": "Professional — 12 000 000 UZS",
        "Enterprise — from 30,000,000 UZS": "Enterprise — 30 000 000 UZS dan",
        "Not sure yet": "Hali aniq emas",
        "Up to 5,000,000 UZS": "5 000 000 UZS gacha",
        "5,000,000 – 12,000,000 UZS": "5 000 000 – 12 000 000 UZS",
        "12,000,000 – 20,000,000 UZS": "12 000 000 – 20 000 000 UZS",
        "20,000,000 – 40,000,000 UZS": "20 000 000 – 40 000 000 UZS",
        "Over 40,000,000 UZS": "40 000 000 UZS dan yuqori",
        "Package comparison": "Paketlarni taqqoslash",
        "Feature": "Imkoniyat",
        "Django backend": "Django backend",
        "Admin dashboard": "Admin panel",
        "Multilingual": "Ko'p tillilik",
        "AI & automation": "AI va avtomatlashtirish",
        "CRM / ERP modules": "CRM / ERP modullari",
        "Technical support": "Texnik xizmat",
        "Basic": "Asosiy",
        "Yes": "Ha",
        "No": "Yo'q",
        "Where required": "Kerak bo'lganda",
        "Content": "Kontent",
        "Expanded": "Kengaytirilgan",
        "Full custom": "To'liq maxsus",
        "Optional": "Ixtiyoriy",
        "Agreed": "Kelishilgan",
        "Telegram (optional)": "Telegram (ixtiyoriy)",
        "Full ecosystem": "To'liq ekotizim",
        "Optional features are quoted separately. The final price depends on the signed technical scope, integrations, effort, licensing, hosting and delivery requirements.":
            "Ixtiyoriy imkoniyatlar alohida hisoblanadi. Yakuniy narx imzolangan texnik hajm, integratsiyalar, mehnat, litsenziya, hosting va yetkazib berish talablariga bog'liq.",

        // Additional services
        "08 / Additional Services": "08 / QO'SHIMCHA XIZMATLAR",
        "Extend your platform": "Platformangizni o'sgan sari",
        "as you grow.": "kengaytiring.",
        "Add-ons are quoted per project after a short technical review. Prices are not fixed until the scope is defined.":
            "Qo'shimcha xizmatlar qisqa texnik ko'rib chiqishdan keyin loyiha bo'yicha hisoblanadi. Narxlar hajm belgilanmaguncha qat'iy emas.",
        "Android & iOS Applications": "Android va iOS ilovalari",
        "Native or cross-platform apps connected to your systems.":
            "Tizimlaringizga ulangan nativ yoki kross-platforma ilovalar.",
        "Advanced AI Integration": "Ilg'or AI integratsiyasi",
        "Assistants, search and document processing in your workflow.":
            "Jarayoningizda yordamchilar, qidiruv va hujjat qayta ishlash.",
        "Custom ERP Modules": "Maxsus ERP modullari",
        "Finance, inventory, HR and operations modules.":
            "Moliya, inventar, HR va operatsiyalar modullari.",
        "Advanced CRM Modules": "Ilg'or CRM modullari",
        "Sales pipelines, clients and communication history.":
            "Savdo bosqichlari, mijozlar va muloqot tarixi.",
        "Complex API Ecosystems": "Murakkab API ekotizimlari",
        "Connections between platforms, services and partners.":
            "Platformalar, xizmatlar va hamkorlar o'rtasidagi ulanishlar.",
        "Additional Branches": "Qo'shimcha filiallar",
        "Multi-branch access, roles and reporting.":
            "Ko'p filialli kirish, rollar va hisobotlar.",
        "Advanced Reporting": "Ilg'or hisobotlar",
        "Custom KPIs, exports and management dashboards.":
            "Maxsus KPI, eksport va boshqaruv panellari.",
        "Custom Business Automation": "Maxsus biznes avtomatlashtirish",
        "Automated approvals, notifications and routines.":
            "Avtomatik tasdiqlar, xabarnomalar va tartiblar.",
        "Ongoing Maintenance": "Doimiy texnik xizmat",
        "Updates, monitoring and technical support.":
            "Yangilanishlar, monitoring va texnik qo'llab-quvvatlash.",
        "Dedicated Infrastructure": "Maxsus infratuzilma",
        "Cloud, VPS, security and backup configuration.":
            "Bulut, VPS, xavfsizlik va zaxira nusxa sozlash.",
        "Request a project quote": "Loyiha uchun taklif so'rash",

        // FAQ
        "09 / FAQ": "09 / SAVOL-JAVOB",
        "Questions,": "Savollar,",
        "answered clearly.": "aniq javoblar bilan.",
        "What to expect before you start a project with AUREN.":
            "AUREN bilan loyihani boshlashdan oldin nimani kutasiz.",
        "How does the project process work?": "Loyiha jarayoni qanday ishlaydi?",
        "Every project follows seven steps: discovery, strategy, design, engineering, quality assurance, deployment and support. You approve the scope, design and final build before deployment.":
            "Har bir loyiha yetti bosqichdan o'tadi: tanishuv, strategiya, dizayn, muhandislik, sifat nazorati, joylashtirish va qo'llab-quvvatlash. Joylashtirishdan oldin siz hajm, dizayn va yakuniy mahsulotni tasdiqlaysiz.",
        "How is the final price calculated?": "Yakuniy narx qanday hisoblanadi?",
        "The price depends on the signed technical scope, integrations, effort, licensing, hosting and delivery requirements. Package prices are starting points; optional modules are quoted separately.":
            "Narx imzolangan texnik hajm, integratsiyalar, mehnat, litsenziya, hosting va yetkazib berish talablariga bog'liq. Paket narxlari boshlang'ich nuqtadir; ixtiyoriy modullar alohida hisoblanadi.",
        "How long does development take?": "Ishlab chiqish qancha vaqt oladi?",
        "The timeline depends on the scope and is agreed in writing before work starts. A landing page takes less time than an enterprise platform.":
            "Muddat loyiha hajmiga bog'liq va ish boshlanishidan oldin yozma kelishiladi. Landing sahifa korxona platformasidan kamroq vaqt oladi.",
        "Can an existing website be redesigned?": "Mavjud veb-saytni qayta dizayn qilish mumkinmi?",
        "Yes. We can redesign an existing website or rebuild it on a stronger Django foundation while keeping the content and structure that already work.":
            "Ha. Mavjud saytni qayta dizayn qilamiz yoki allaqachon yaxshi ishlaydigan kontent va tuzilmani saqlab, kuchliroq Django asosida qayta quramiz.",
        "Can AUREN build an enterprise platform?": "AUREN korxona platformasini qurishi mumkinmi?",
        "Yes. We build custom portals, CRM and ERP systems, multi-branch management, document workflow and role-based access dashboards.":
            "Ha. Biz maxsus portallar, CRM va ERP tizimlari, ko'p filialli boshqaruv, hujjat jarayonlari va rolga asoslangan kirish panellarini yaratamiz.",
        "Can you integrate CRM and ERP systems?": "CRM va ERP tizimlarini integratsiya qila olasizmi?",
        "Yes. We connect business systems through REST APIs, webhooks and direct integrations, and build custom modules where needed.":
            "Ha. Biznes tizimlarini REST API, webhook va bevosita integratsiyalar orqali ulaymiz, zarur bo'lsa maxsus modullar yaratamiz.",
        "Can you develop AI-powered applications?": "AI asosidagi ilovalarni ishlab chiqa olasizmi?",
        "Yes. We build AI assistants, chatbots, intelligent search, recommendation systems and document processing, subject to the required AI provider.":
            "Ha. Kerakli AI provayderi mavjud bo'lsa, AI yordamchilari, chat-botlar, aqlli qidiruv, tavsiya tizimlari va hujjat qayta ishlashni yaratamiz.",
        "Which payment systems can be integrated?": "Qaysi to'lov tizimlarini integratsiya qilish mumkin?",
        "Payment integration depends on the provider available for your business and region. The chosen gateway is agreed in the project scope.":
            "To'lov integratsiyasi biznesingiz va hududingiz uchun mavjud provayderga bog'liq. Tanlangan shlyuz loyiha hajmida kelishiladi.",
        "Who owns the delivered source code?": "Yetkazilgan manba kod kimga tegishli?",
        "Code ownership is agreed in the project contract. It is normally transferred to the client after full payment, unless the contract says otherwise.":
            "Kod egaligi loyiha shartnomasida kelishiladi. Odatda to'liq to'lovdan keyin mijozga o'tadi, shartnomada boshqacha ko'rsatilmagan bo'lsa.",
        "Is technical support available?": "Texnik qo'llab-quvvatlash mavjudmi?",
        "Yes. Support and maintenance are agreed per project. Their duration and scope are written in the contract.":
            "Ha. Qo'llab-quvvatlash va xizmat har bir loyiha uchun alohida kelishiladi. Muddat va hajm shartnomada ko'rsatiladi.",
        "What information is needed to start?": "Boshlash uchun qanday ma'lumot kerak?",
        "Tell us your business, goals, required features, examples you like, preferred timeline and budget range. Send the enquiry form and we will reply with next steps.":
            "Biznesingiz, maqsadlaringiz, kerakli funksiyalar, yoqtirgan namunalar, muddat va byudjet oralig'ini aytib bering. So'rov formasini yuboring, biz keyingi qadamlar bilan javob beramiz.",

        // Contact (updated)
        "10 / Start Your Project": "10 / LOYIHANI BOSHLASH",
        "Let's engineer": "Keling, keyingi platformangizni",
        "your next platform.": "birga quramiz.",
        "Full Name": "To'liq ism",
        "Enter your full name": "To'liq ismingizni kiriting",
        "Company Name": "Kompaniya nomi",
        "Your company (optional)": "Kompaniyangiz (ixtiyoriy)",
        "Service Category": "Xizmat toifasi",
        "Selected Package": "Tanlangan paket",
        "Estimated Budget": "Taxminiy byudjet",
        "Project Description": "Loyiha tavsifi",
        "Additional Requirements": "Qo'shimcha talablar",
        "Integrations, deadlines, existing systems, anything else (optional)":
            "Integratsiyalar, muddatlar, mavjud tizimlar va boshqa ma'lumotlar (ixtiyoriy)",
        "Your details are used only to respond to your enquiry. Enquiries are saved securely and sent to our team. Read our":
            "Ma'lumotlaringiz faqat so'rovingizga javob berish uchun ishlatiladi. So'rovlar xavfsiz saqlanadi va jamoamizga yuboriladi. Batafsil:",

        // Legal pages
        "Privacy": "Maxfiylik",
        "Policy.": "siyosati.",
        "Terms of": "Foydalanish",
        "Service.": "shartlari.",
        "This policy explains what AUREN does with the information you send through the project enquiry form.":
            "Ushbu siyosat AUREN loyiha so'rov shakli orqali yuborgan ma'lumotlaringiz bilan nima qilishini tushuntiradi.",
        "Last updated: December 2026": "Oxirgi yangilanish: dekabr 2026",
        "These terms explain how project enquiries, pricing and delivery work at AUREN.":
            "Ushbu shartlar AUREN da loyiha so'rovlari, narxlar va yetkazib berish qanday ishlashini tushuntiradi.",
        "Information you provide": "Siz taqdim etgan ma'lumotlar",
        "When you submit the project enquiry form, AUREN stores the details you enter: your name, company name, email address, phone number, selected service, package and budget range, project description and additional requirements.":
            "Loyiha so'rov shaklini yuborganingizda, AUREN kiritgan ma'lumotlaringizni saqlaydi: ismingiz, kompaniya nomi, elektron pochta, telefon raqami, tanlangan xizmat, paket va byudjet oralig'i, loyiha tavsifi va qo'shimcha talablar.",
        "How we use it": "Ulardan qanday foydalanamiz",
        "We use this information only to understand your request and to reply about your project. We do not sell your information or use it for unrelated marketing.":
            "Bu ma'lumotlardan faqat so'rovingizni tushunish va loyihangiz bo'yicha javob berish uchun foydalanamiz. Ma'lumotlaringizni sotmaymiz yoki aloqasi bo'lmagan marketing uchun ishlatmaymiz.",
        "Storage and sharing": "Saqlash va ulashish",
        "Enquiries are stored in the AUREN database and sent to the AUREN team through a private Telegram notification. This notification exists so the team can respond quickly. Access is limited to the people who manage project enquiries.":
            "So'rovlar AUREN ma'lumotlar bazasida saqlanadi va xususiy Telegram xabarnomasi orqali AUREN jamoasiga yuboriladi. Bu xabarnoma jamoa tez javob berishi uchun mavjud. Kirish faqat loyiha so'rovlarini boshqaradigan shaxslar bilan cheklangan.",
        "AI assistant": "AI yordamchi",
        "When the AUREN AI assistant is enabled, the messages you send to it are processed by the configured AI provider so it can reply. Do not send sensitive personal or financial information to the assistant. For a tailored quote, use the project enquiry form.":
            "AUREN AI yordamchi yoqilganda, unga yuborgan xabarlaringiz javob berishi uchun sozlangan AI provayderi tomonidan qayta ishlanadi. Yordamchiga maxfiy shaxsiy yoki moliyaviy ma'lumot yubormang. Loyihangizga mos taklif uchun so'rov shaklidan foydalaning.",
        "Retention and your rights": "Saqlash muddati va sizning huquqlaringiz",
        "Enquiries are kept for as long as needed to handle your request and any project that follows. You can ask us to correct or delete the information you sent by writing to the contact email on this website.":
            "So'rovlar sizning murojaatingiz va undan keyingi loyihani ko'rib chiqish uchun zarur bo'lgan vaqtgacha saqlanadi. Ushbu saytdagi aloqa pochtasiga yozib, yuborgan ma'lumotlaringizni tuzatish yoki o'chirishni so'rashingiz mumkin.",
        "Cookies and local storage": "Cookie va mahalliy xotira",
        "The website stores your language and theme choice in your browser so your selection is kept. The site does not use advertising cookies.":
            "Sayt til va mavzu tanlovingizni brauzeringizda saqlaydi. Sayt reklama cookie fayllaridan foydalanmaydi.",
        "Return to the enquiry form": "So'rov formasiga qaytish",
        "Enquiries and proposals": "So'rovlar va takliflar",
        "Information on this website describes AUREN services and starting price ranges. It is not a binding offer. Every project is defined by a separate written scope that lists the work, features, integrations, timeline and final price.":
            "Ushbu saytdagi ma'lumotlar AUREN xizmatlari va boshlang'ich narx oralig'ini tavsiflaydi. Bu majburiy taklif emas. Har bir loyiha ish, funksiyalar, integratsiyalar, muddat va yakuniy narxni ko'rsatuvchi alohida yozma hajm bilan belgilanadi.",
        "Pricing": "Narxlar",
        "Displayed package prices are starting points for the described scope. The final price depends on the signed technical scope, integrations, effort, licensing, hosting and delivery requirements. Optional modules are quoted separately.":
            "Ko'rsatilgan paket narxlari tavsiflangan hajm uchun boshlang'ich nuqtadir. Yakuniy narx imzolangan texnik hajm, integratsiyalar, mehnat, litsenziya, hosting va yetkazib berish talablariga bog'liq. Ixtiyoriy modullar alohida hisoblanadi.",
        "Demonstration projects": "Namoyish loyihalari",
        "The projects shown in the portfolio are working demonstrations built by AUREN. They are labelled as demonstrations and are not presented as completed client work.":
            "Portfelda ko'rsatilgan loyihalar AUREN tomonidan yaratilgan ishlaydigan namoyishlardir. Ular namoyish sifatida belgilangan va yakunlangan mijoz ishi sifatida taqdim etilmaydi.",
        "Source code and ownership": "Manba kodi va egalik",
        "The ownership of the delivered source code is agreed in the project contract. It is normally transferred to the client after full payment, unless the contract says otherwise.":
            "Yetkazilgan manba kod egaligi loyiha shartnomasida kelishiladi. Odatda to'liq to'lovdan keyin mijozga o'tadi, shartnomada boshqacha ko'rsatilmagan bo'lsa.",
        "Support and maintenance": "Qo'llab-quvvatlash va texnik xizmat",
        "Technical support is agreed per project. Its duration, response scope and price are written in the contract and are not included automatically in every package.":
            "Texnik qo'llab-quvvatlash har bir loyiha uchun kelishiladi. Uning muddati, qamrovi va narxi shartnomada yoziladi va har bir paketga avtomatik kirmaydi.",
        "Contact": "Aloqa",
        "For questions about these terms, write to the contact email on this website or use the project enquiry form.":
            "Ushbu shartlar bo'yicha savollar uchun saytdagi aloqa pochtasiga yozing yoki loyiha so'rov shaklidan foydalaning."
    };

    const originalText = new Map();
    const originalAttributes = new Map();
    const translatedAttributes = ["aria-label", "placeholder", "title", "alt", "data-chat-suggestion"];
    const english = "en";
    let currentLanguage = root.dataset.language === "uz" ? "uz" : english;

    function translate(value, language) {
        return language === "uz" ? (textTranslations[value] || value) : value;
    }

    function rememberContent() {
        const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
        let node;
        while ((node = walker.nextNode())) {
            if (node.parentElement && node.parentElement.closest("script, style")) continue;
            originalText.set(node, node.nodeValue);
        }

        document.querySelectorAll("*").forEach((element) => {
            translatedAttributes.forEach((attribute) => {
                if (element.hasAttribute(attribute)) {
                    originalAttributes.set(`${attribute}:${originalAttributes.size}`, {
                        element,
                        attribute,
                        value: element.getAttribute(attribute)
                    });
                }
            });
        });
    }

    function sectionAtReadingPosition() {
        const sections = Array.from(document.querySelectorAll("main section[id]"));
        return sections.find((section) => {
            const rect = section.getBoundingClientRect();
            return rect.top <= 125 && rect.bottom > 125;
        }) || sections.find((section) => section.getBoundingClientRect().top >= 0);
    }

    function applyLanguage(language, preserveSection) {
        const section = preserveSection ? sectionAtReadingPosition() : null;
        const previousTop = section ? section.getBoundingClientRect().top : 0;
        currentLanguage = language;
        root.dataset.language = language;
        root.lang = language;

        originalText.forEach((value, node) => {
            const content = value.trim();
            if (!content) return;
            const leading = value.match(/^\s*/)[0];
            const trailing = value.match(/\s*$/)[0];
            node.nodeValue = `${leading}${translate(content, language)}${trailing}`;
        });

        originalAttributes.forEach(({ element, attribute, value }) => {
            element.setAttribute(attribute, translate(value, language));
        });

        // Static SEO titles stay authored per page; only the homepage title is localized.
        if (root.dataset.page === "home") {
            document.title = language === "uz"
                ? "AUREN — Raqamli kelajakni mukammal muhandislik bilan yaratamiz"
                : "AUREN — Engineering The Digital Future";
            const description = document.querySelector('meta[name="description"]');
            if (description) {
                description.content = language === "uz"
                    ? "AUREN — premium veb-saytlar, korxona platformalari, elektron savdo tizimlari, sun'iy intellekt, avtomatlashtirish va biznes dasturlarini loyihalashtiruvchi raqamli muhandislik kompaniyasi."
                    : "AUREN is a digital engineering company. We design and engineer premium websites, enterprise platforms, e-commerce systems, artificial intelligence, automation and business software.";
            }
        }

        document.querySelectorAll("[data-language-option]").forEach((button) => {
            const selected = button.dataset.languageOption === language;
            button.setAttribute("aria-pressed", String(selected));
            button.classList.toggle("is-active", selected);
        });
        document.querySelectorAll(".menu-toggle").forEach((button) => {
            const isOpen = button.getAttribute("aria-expanded") === "true";
            button.setAttribute("aria-label", window.AurenUI.t(isOpen ? "Close menu" : "Open menu"));
        });
        const assistantPanel = document.getElementById("assistantPanel");
        const assistantToggle = document.getElementById("assistantToggle");
        if (assistantToggle) {
            assistantToggle.setAttribute("aria-label", window.AurenUI.t(
                assistantPanel && !assistantPanel.hidden ? "Close AUREN AI" : "Open AUREN AI"
            ));
        }
        updateTheme(root.dataset.theme === "light" ? "light" : "dark");

        if (section) {
            const newTop = section.getBoundingClientRect().top;
            window.scrollBy(0, newTop - previousTop);
        }
        root.dataset.uiReady = "true";
        root.dispatchEvent(new CustomEvent("auren-language-change", {
            detail: { language }
        }));
    }

    function persist(key, value) {
        try {
            localStorage.setItem(key, value);
        } catch (error) {
            // The current selection still applies when storage is unavailable.
        }
    }

    function updateTheme(theme) {
        root.dataset.theme = theme;
        const button = document.getElementById("themeToggle");
        const icon = document.getElementById("themeIcon");
        const isDark = theme === "dark";
        if (button) {
            button.setAttribute("aria-label", window.AurenUI.t(
                isDark ? "Switch to light theme" : "Switch to dark theme"
            ));
        }
        if (icon) icon.textContent = isDark ? "☾" : "☀";
        const themeColor = document.querySelector('meta[name="theme-color"]');
        if (themeColor) themeColor.content = isDark ? "#0B0B0D" : "#F4F0E8";
    }

    window.AurenUI = {
        t: (value) => translate(value, currentLanguage),
        getLanguage: () => currentLanguage
    };
    // Backwards-compatible alias.
    window.NexoraUI = window.AurenUI;

    rememberContent();
    applyLanguage(currentLanguage, false);

    document.querySelectorAll("[data-language-option]").forEach((button) => {
        button.addEventListener("click", () => {
            const language = button.dataset.languageOption;
            if (language === currentLanguage) return;
            persist("auren-language", language);
            applyLanguage(language, true);
        });
    });

    const themeToggle = document.getElementById("themeToggle");
    if (themeToggle) {
        themeToggle.addEventListener("click", () => {
            const theme = root.dataset.theme === "dark" ? "light" : "dark";
            persist("auren-theme", theme);
            root.classList.add("theme-transitioning");
            updateTheme(theme);
            window.setTimeout(() => root.classList.remove("theme-transitioning"), 320);
        });
    }

    const widget = document.getElementById("assistantWidget");
    const backdrop = document.getElementById("assistantBackdrop");
    const panel = document.getElementById("assistantPanel");
    const toggle = document.getElementById("assistantToggle");
    const close = document.getElementById("assistantClose");
    const messages = document.getElementById("assistantMessages");
    const suggestions = document.getElementById("assistantSuggestions");
    const chatForm = document.getElementById("assistantForm");
    const input = document.getElementById("assistantInput");
    const formStatus = document.getElementById("assistantFormStatus");
    const sendButton = chatForm ? chatForm.querySelector('button[type="submit"]') : null;
    const csrfInput = chatForm ? chatForm.querySelector('[name="csrfmiddlewaretoken"]') : null;

    const INPUT_MAX_HEIGHT = 136;
    // /api/assistant/ accepts at most 8 history entries, 1,000 chars each.
    const HISTORY_PRIOR_ITEMS = 7;
    const HISTORY_ITEM_MAX_LENGTH = 1000;
    const history = [];
    let requestSequence = 0;
    let activeRequestId = 0;
    let isSending = false;
    let lastFocusedElement = null;
    let scrollLockState = null;

    const backgroundRegions = [
        document.querySelector(".skip-link"),
        document.getElementById("siteHeader"),
        document.querySelector("main"),
        document.querySelector(".site-footer")
    ].filter(Boolean);

    function scrollToLatest() {
        if (messages) messages.scrollTop = messages.scrollHeight;
    }

    function addMessage(role, text, retryText) {
        const message = document.createElement("article");
        message.className = `chat-message chat-message-${role}`;

        const label = document.createElement("span");
        label.className = "chat-message-label";
        label.textContent = role === "user"
            ? window.AurenUI.t("You")
            : (role === "error" ? window.AurenUI.t("Error") : "AUREN AI");

        const content = document.createElement("p");
        content.className = "chat-message-content";
        content.textContent = text;

        message.append(label, content);

        if (role === "error" && retryText) {
            const retryButton = document.createElement("button");
            retryButton.type = "button";
            retryButton.className = "chat-retry";
            retryButton.textContent = window.AurenUI.t("Try again");
            retryButton.disabled = isSending;
            retryButton.addEventListener("click", () => {
                if (isSending || panel.hidden) return;
                input.value = retryText;
                autoResizeInput();
                clearFormError();
                input.focus({ preventScroll: true });
                submitChatForm();
            });
            message.append(retryButton);
        }

        messages.append(message);
        scrollToLatest();
        return message;
    }

    function showTyping() {
        messages.querySelectorAll(".chat-typing").forEach((node) => node.remove());
        const indicator = document.createElement("div");
        indicator.className = "chat-typing";
        indicator.setAttribute("aria-label", window.AurenUI.t("Typing"));
        indicator.append(
            document.createElement("span"),
            document.createElement("span"),
            document.createElement("span")
        );
        messages.append(indicator);
        scrollToLatest();
        return indicator;
    }

    function autoResizeInput() {
        if (!input) return;
        input.style.height = "auto";
        input.style.height = `${Math.min(input.scrollHeight, INPUT_MAX_HEIGHT)}px`;
        input.style.overflowY = input.scrollHeight > INPUT_MAX_HEIGHT ? "auto" : "hidden";
    }

    function clearFormError() {
        if (!input || !chatForm) return;
        input.removeAttribute("aria-invalid");
        chatForm.classList.remove("is-invalid");
        if (formStatus) formStatus.textContent = "";
    }

    function showFormError(messageKey) {
        input.setAttribute("aria-invalid", "true");
        chatForm.classList.add("is-invalid");
        if (formStatus) formStatus.textContent = window.AurenUI.t(messageKey);
    }

    function setSendingState(sending) {
        isSending = sending;
        if (chatForm) {
            chatForm.classList.toggle("is-sending", sending);
            chatForm.setAttribute("aria-busy", String(sending));
        }
        if (sendButton) {
            sendButton.disabled = sending;
            sendButton.classList.toggle("is-loading", sending);
            if (sending) sendButton.setAttribute("aria-busy", "true");
            else sendButton.removeAttribute("aria-busy");
        }
        if (suggestions) {
            suggestions.querySelectorAll("button").forEach((button) => {
                button.disabled = sending;
            });
        }
        if (messages) {
            messages.querySelectorAll(".chat-retry").forEach((button) => {
                button.disabled = sending;
            });
        }
    }

    function lockBackgroundScroll() {
        if (scrollLockState) return;
        scrollLockState = {
            htmlOverflow: root.style.overflow,
            bodyOverflow: document.body.style.overflow,
            bodyPaddingRight: document.body.style.paddingRight,
            bodyOverscroll: document.body.style.overscrollBehavior
        };
        const scrollbarWidth = window.innerWidth - document.documentElement.clientWidth;
        if (scrollbarWidth > 0) {
            const currentPadding = parseFloat(window.getComputedStyle(document.body).paddingRight) || 0;
            document.body.style.paddingRight = `${currentPadding + scrollbarWidth}px`;
        }
        root.style.overflow = "hidden";
        document.body.style.overflow = "hidden";
        document.body.style.overscrollBehavior = "none";
    }

    function unlockBackgroundScroll() {
        if (!scrollLockState) return;
        root.style.overflow = scrollLockState.htmlOverflow;
        document.body.style.overflow = scrollLockState.bodyOverflow;
        document.body.style.paddingRight = scrollLockState.bodyPaddingRight;
        document.body.style.overscrollBehavior = scrollLockState.bodyOverscroll;
        scrollLockState = null;
    }

    function setBackgroundInert(inert) {
        backgroundRegions.forEach((region) => {
            if ("inert" in region) region.inert = inert;
        });
    }

    function setChatOpen(open) {
        if (!panel || !toggle) return;

        if (open) {
            if (!panel.hidden) return;
            lastFocusedElement = document.activeElement instanceof HTMLElement
                ? document.activeElement
                : toggle;
            panel.hidden = false;
            panel.setAttribute("aria-hidden", "false");
            if (backdrop) backdrop.hidden = false;
            if (widget) widget.classList.add("is-open");
            root.classList.add("chat-modal-open");
            toggle.setAttribute("aria-expanded", "true");
            toggle.setAttribute("aria-label", window.AurenUI.t("Close AUREN AI"));
            lockBackgroundScroll();
            setBackgroundInert(true);
            clearFormError();
            requestAnimationFrame(() => {
                autoResizeInput();
                scrollToLatest();
                input.focus({ preventScroll: true });
            });
            return;
        }

        if (panel.hidden) return;
        panel.hidden = true;
        panel.setAttribute("aria-hidden", "true");
        if (backdrop) backdrop.hidden = true;
        if (widget) widget.classList.remove("is-open");
        root.classList.remove("chat-modal-open");
        toggle.setAttribute("aria-expanded", "false");
        toggle.setAttribute("aria-label", window.AurenUI.t("Open AUREN AI"));
        unlockBackgroundScroll();
        setBackgroundInert(false);

        const canRestore = lastFocusedElement
            && lastFocusedElement !== document.body
            && lastFocusedElement.isConnected
            && !panel.contains(lastFocusedElement);
        (canRestore ? lastFocusedElement : toggle).focus({ preventScroll: true });
        if (document.activeElement !== lastFocusedElement && document.activeElement !== toggle) {
            toggle.focus({ preventScroll: true });
        }
        lastFocusedElement = null;
    }

    function submitChatForm() {
        if (isSending || !chatForm) return;
        if (typeof chatForm.requestSubmit === "function") chatForm.requestSubmit();
        else chatForm.dispatchEvent(new Event("submit", { bubbles: true, cancelable: true }));
    }

    if (panel && toggle && close && messages && chatForm && input && sendButton) {
        function resetChat() {
            requestSequence += 1;
            activeRequestId = requestSequence;
            history.length = 0;
            messages.replaceChildren();
            if (suggestions) suggestions.hidden = false;
            input.value = "";
            clearFormError();
            autoResizeInput();
            setSendingState(false);
            addMessage(
                "assistant",
                window.AurenUI.t("Hello! I’m AUREN AI. I can help you choose a website type, understand our process, and shape your project brief. Pricing depends on the scope and requirements.")
            );
        }

        resetChat();
        root.addEventListener("auren-language-change", resetChat);

        toggle.addEventListener("click", () => setChatOpen(panel.hidden));
        close.addEventListener("click", () => setChatOpen(false));
        if (backdrop) backdrop.addEventListener("click", () => setChatOpen(false));

        document.addEventListener("keydown", (event) => {
            if (panel.hidden) return;

            if (event.key === "Escape") {
                event.preventDefault();
                event.stopPropagation();
                setChatOpen(false);
                return;
            }

            if (event.key !== "Tab") return;
            const focusable = Array.from(panel.querySelectorAll(
                'button:not([disabled]), textarea:not([disabled]), a[href], input:not([disabled]), [tabindex]:not([tabindex="-1"])'
            )).filter((element) => element.getClientRects().length > 0);

            if (!focusable.length) {
                event.preventDefault();
                panel.focus({ preventScroll: true });
                return;
            }

            const first = focusable[0];
            const last = focusable[focusable.length - 1];
            const active = document.activeElement;
            if (event.shiftKey) {
                if (active === first || !panel.contains(active)) {
                    event.preventDefault();
                    last.focus({ preventScroll: true });
                }
            } else if (active === last || !panel.contains(active)) {
                event.preventDefault();
                first.focus({ preventScroll: true });
            }
        });

        if (suggestions) {
            suggestions.querySelectorAll("[data-chat-suggestion]").forEach((button) => {
                button.addEventListener("click", () => {
                    if (isSending) return;
                    const suggestion = (button.dataset.chatSuggestion || button.textContent).trim();
                    if (!suggestion) return;
                    input.value = suggestion;
                    autoResizeInput();
                    clearFormError();
                    submitChatForm();
                });
            });
        }

        input.addEventListener("input", () => {
            autoResizeInput();
            if (input.getAttribute("aria-invalid") === "true") clearFormError();
        });

        input.addEventListener("keydown", (event) => {
            if (event.key !== "Enter" || event.shiftKey || event.isComposing) return;
            event.preventDefault();
            submitChatForm();
        });

        chatForm.addEventListener("submit", async (event) => {
            event.preventDefault();
            if (isSending) return;

            const message = input.value.trim();
            if (!message) {
                showFormError("Please enter a message before sending.");
                input.focus({ preventScroll: true });
                return;
            }
            if (message.length > 1000) {
                showFormError("Messages must be 1,000 characters or fewer.");
                input.focus({ preventScroll: true });
                return;
            }

            clearFormError();
            setSendingState(true);
            addMessage("user", message);
            input.value = "";
            autoResizeInput();
            const typing = showTyping();
            const requestId = ++requestSequence;
            activeRequestId = requestId;

            const priorTurns = history.slice(-HISTORY_PRIOR_ITEMS)
                .map((item) => ({
                    role: item.role,
                    content: item.content.slice(0, HISTORY_ITEM_MAX_LENGTH)
                }))
                .filter((item) => item.content.trim());
            const requestHistory = [...priorTurns, { role: "user", content: message }];

            try {
                const csrfToken = csrfInput ? csrfInput.value : "";
                const response = await fetch("/api/assistant/", {
                    method: "POST",
                    credentials: "same-origin",
                    headers: {
                        "Content-Type": "application/json",
                        "X-CSRFToken": csrfToken
                    },
                    body: JSON.stringify({
                        message,
                        language: currentLanguage,
                        history: requestHistory
                    })
                });
                const result = await response.json().catch(() => null);
                if (requestId !== activeRequestId) return;

                typing.remove();

                if (!response.ok || !result || result.success !== true || typeof result.reply !== "string" || !result.reply.trim()) {
                    const errorMessages = {
                        provider_not_configured: "AUREN AI isn't ready yet. You can still send your project enquiry using the contact form.",
                        rate_limited: "Too many messages in a short time. Please wait a moment and try again.",
                        provider_timeout: "The assistant took too long to respond. Please try again.",
                        provider_error: "The assistant is temporarily unavailable. Please try again later.",
                        invalid_message: "Please enter a message before sending.",
                        invalid_history: "The assistant is temporarily unavailable. Please try again later.",
                        request_too_large: "Messages must be 1,000 characters or fewer."
                    };
                    const errorCode = result ? result.error_code : "";
                    const key = errorMessages[errorCode] || "The assistant is temporarily unavailable. Please try again later.";
                    addMessage("error", window.AurenUI.t(key), message);
                    if (!input.value.trim()) {
                        input.value = message;
                        autoResizeInput();
                    }
                    return;
                }

                const reply = result.reply;
                addMessage("assistant", reply);
                history.push(
                    { role: "user", content: message },
                    { role: "assistant", content: reply.slice(0, HISTORY_ITEM_MAX_LENGTH) }
                );
                if (history.length > 40) history.splice(0, history.length - 40);
            } catch (error) {
                if (requestId !== activeRequestId) return;
                typing.remove();
                addMessage("error", window.AurenUI.t("We couldn't reach the assistant. Please check your connection and try again."), message);
                if (!input.value.trim()) {
                    input.value = message;
                    autoResizeInput();
                }
            } finally {
                if (requestId === activeRequestId) {
                    typing.remove();
                    setSendingState(false);
                    scrollToLatest();
                    if (!panel.hidden) input.focus({ preventScroll: true });
                }
            }
        });
    }
})();
