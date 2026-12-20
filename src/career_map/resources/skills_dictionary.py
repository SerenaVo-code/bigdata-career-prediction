"""Từ điển kỹ năng – phương pháp A (dò theo từ điển).
Mỗi kỹ năng: ma, ten (tên hiển thị cho học sinh), nhom, ap_dung (danh sách mã nghề hoặc "ALL"), mau (biểu thức chính quy).
Quy ước: văn bản đã viết thường + chuẩn hóa NFC. Biểu thức viết theo cú pháp chung của Python re và Java regex
(Spark sẽ tự thêm cờ (?U) để \\b hiểu chữ có dấu). Không dùng lookbehind độ dài thay đổi.
Nhóm: SO_AI (số & AI) · CONG_CU (công cụ/phần mềm) · CHUYEN_MON (kiến thức nghề) · NGOAI_NGU · MEM (kỹ năng mềm) · CHUNG_CHI
"""
NGHE_CHON = ["KE_TOAN", "MARKETING", "CNTT", "THIET_KE", "XAY_DUNG", "KS_DIEN", "DU_LIEU"]
ALL = "ALL"
K = []
def kn(ma, ten, nhom, ap_dung, mau): K.append(dict(ma=ma, ten=ten, nhom=nhom, ap_dung=ap_dung, mau=mau))

# ---------------- Chung cho mọi nghề ----------------
kn("AI_TAO_SINH", "Dùng công cụ AI (ChatGPT, Copilot, AI tạo sinh…)", "SO_AI", ALL,
   r"trí tuệ nhân tạo|chat ?gpt|\bgpt|\bgemini\b|copilot|midjourney|stable diffusion|\bllms?\b|\bgen ?ai\b|generative ai|ai tạo sinh"
   r"|\bprompts?\b|prompt engineering|\bai (tools?|tạo sinh|generative|chatbot|agents?|engineer|models?|solutions?|applications?)\b"
   r"|(công cụ|ứng dụng|áp dụng|sử dụng|tích hợp|kiến thức về|hiểu biết về|kỹ năng) (các )?(công cụ |nền tảng )?ai\b")
kn("TU_DONG_HOA", "Tự động hóa quy trình (RPA, macro, Power Automate…)", "SO_AI", ALL,
   r"tự động hóa quy trình|\brpa\b|power automate|zapier|\bn8n\b|\bmacros?\b|\bvba\b|automation tools?|tự động hóa công việc")
kn("PHAN_TICH_DL", "Phân tích dữ liệu, số liệu", "SO_AI", ALL,
   r"phân tích dữ liệu|phân tích số liệu|data analy|xử lý dữ liệu|xử lý số liệu|báo cáo phân tích|dashboard|trực quan hóa dữ liệu|data visuali|data[- ]driven")
kn("EXCEL", "Excel / Google Sheets", "CONG_CU", ALL,
   r"\bexcel\b|google sheets?|spreadsheet|pivot|vlookup|xlookup|hàm excel|bảng tính")
kn("BI", "Công cụ BI (Power BI, Tableau, Looker…)", "CONG_CU", ALL,
   r"power ?bi\b|tableau|looker|data studio|metabase|qlik|superset")
kn("SQL", "SQL / truy vấn cơ sở dữ liệu", "CONG_CU", ALL,
   r"\bsql\b|mysql|postgres|sql server|t-sql|pl/sql|truy vấn dữ liệu")
kn("PYTHON", "Python", "CONG_CU", ALL, r"\bpython\b|django|flask|fastapi|pandas|numpy")
kn("TIN_HOC_VP", "Tin học văn phòng (Word, PowerPoint…)", "CONG_CU", ALL,
   r"tin học văn phòng|ms office|microsoft office|\bword\b|powerpoint|office 365|google workspace|vi tính văn phòng")
kn("QL_DU_AN", "Quản lý dự án (MS Project, Agile…)", "CHUYEN_MON", ALL,
   r"quản lý dự án|project management|\bpmp\b|ms project|microsoft project|primavera")
kn("TIENG_ANH", "Tiếng Anh", "NGOAI_NGU", ALL,
   r"tiếng anh|\benglish\b|toeic|ielts|toefl|anh văn|ngoại ngữ anh")
kn("TIENG_TRUNG", "Tiếng Trung", "NGOAI_NGU", ALL, r"tiếng trung|tiếng hoa|\bhsk|chinese|mandarin")
kn("TIENG_NHAT", "Tiếng Nhật", "NGOAI_NGU", ALL, r"tiếng nhật|\bjlpt\b|japanese")
kn("TIENG_HAN", "Tiếng Hàn", "NGOAI_NGU", ALL, r"tiếng hàn|topik|korean")
kn("GIAO_TIEP", "Giao tiếp", "MEM", ALL, r"giao tiếp|communication")
kn("LAM_VIEC_NHOM", "Làm việc nhóm", "MEM", ALL, r"làm việc nhóm|teamwork|team work|tinh thần đồng đội|phối hợp nhóm|làm việc theo nhóm")
kn("GIAI_QUYET_VD", "Giải quyết vấn đề", "MEM", ALL, r"giải quyết vấn đề|problem[- ]solving|xử lý tình huống")
kn("QL_THOI_GIAN", "Quản lý thời gian, sắp xếp công việc", "MEM", ALL,
   r"quản lý thời gian|sắp xếp công việc|time management|lập kế hoạch công việc|quản lý công việc cá nhân")
kn("CHIU_AP_LUC", "Chịu áp lực công việc", "MEM", ALL, r"chịu (được )?áp lực|work(ing)? under pressure")
kn("TU_HOC", "Tự học, ham học hỏi", "MEM", ALL,
   r"tự học|ham học|học hỏi|cầu tiến|self[- ]learn|eager to learn|cập nhật kiến thức|tìm hiểu công nghệ mới")
kn("SANG_TAO", "Sáng tạo", "MEM", ALL, r"sáng tạo|creative|creativity|ý tưởng mới")
kn("THUYET_TRINH", "Thuyết trình", "MEM", ALL, r"thuyết trình|presentation|kỹ năng trình bày|khả năng trình bày")
kn("DAM_PHAN", "Đàm phán, thuyết phục", "MEM", ALL, r"đàm phán|thương lượng|negotiat|thuyết phục")
kn("TU_DUY_PT", "Tư duy phân tích, logic, phản biện", "MEM", ALL,
   r"tư duy phân tích|tư duy logic|tư duy phản biện|critical thinking|analytical|khả năng phân tích|kỹ năng phân tích|tư duy hệ thống|tư duy chiến lược|strategic thinking")
kn("CAN_THAN", "Cẩn thận, tỉ mỉ", "MEM", ALL, r"cẩn thận|tỉ mỉ|kỹ lưỡng|chú ý đến chi tiết|detail[- ]oriented|attention to detail")
kn("TRACH_NHIEM", "Tinh thần trách nhiệm, chủ động", "MEM", ALL,
   r"tinh thần trách nhiệm|có trách nhiệm|trách nhiệm cao|tính chủ động|chủ động trong công việc|proactive|sense of responsibility|\bchủ động\b")
kn("TRUNG_THUC", "Trung thực, chính trực", "MEM", ALL, r"trung thực|\bhonest|integrity|liêm chính")
kn("DOC_LAP", "Làm việc độc lập", "MEM", ALL, r"làm việc độc lập|độc lập trong công việc|work(ing)? independently|independent")
kn("THAI_DO", "Chăm chỉ, nhiệt tình, nhanh nhẹn", "MEM", ALL,
   r"chăm chỉ|nhiệt tình|năng động|nhanh nhẹn|chịu khó|siêng năng|hard[- ]?working|enthusias|\bdynamic\b")
kn("LAP_KE_HOACH", "Lập kế hoạch", "MEM", ALL, r"lập kế hoạch|kỹ năng (lên )?kế hoạch|\bplanning\b")
kn("LINH_HOAT", "Linh hoạt, thích nghi", "MEM", ALL, r"linh hoạt|thích nghi|thích ứng|adaptab|flexib")
kn("LANH_DAO", "Lãnh đạo, quản lý đội nhóm", "MEM", ALL,
   r"kỹ năng lãnh đạo|khả năng lãnh đạo|tố chất lãnh đạo|leadership|quản lý đội nhóm|quản lý nhóm|dẫn dắt (đội|nhóm)|team lead")

# ---------------- Kế toán – kiểm toán ----------------
kt = ["KE_TOAN"]
kn("KT_PHAN_MEM", "Phần mềm kế toán (MISA, Fast, Bravo…)", "CONG_CU", kt,
   r"\bmisa\b|fast accounting|phần mềm fast|\bbravo\b|smart ?pro|phần mềm kế toán|accounting software|quickbooks|\bxero\b|\bamis\b|\bfast\b(?![- ]?paced)")
kn("KT_ERP", "Hệ thống ERP (SAP, Oracle, Odoo…)", "CONG_CU", ["KE_TOAN", "CNTT", "DU_LIEU"],
   r"\bsap\b|\berp\b|oracle|odoo|netsuite|dynamics 365|microsoft dynamics")
kn("KT_THUE", "Thuế (kê khai, quyết toán)", "CHUYEN_MON", kt, r"thuế|\btax\b")
kn("KT_HACH_TOAN", "Chứng từ, hạch toán, sổ sách", "CHUYEN_MON", kt,
   r"hạch toán|định khoản|chứng từ|sổ sách|hóa đơn|hoá đơn|bookkeeping|ghi sổ")
kn("KT_BCTC", "Lập báo cáo tài chính / quản trị", "CHUYEN_MON", kt,
   r"báo cáo tài chính|\bbctc\b|financial (statements?|reports?|reporting)|báo cáo quản trị|management report")
kn("KT_CHUAN_MUC", "Chuẩn mực, chế độ kế toán (VAS, IFRS, TT200…)", "CHUYEN_MON", kt,
   r"chuẩn mực kế toán|chế độ kế toán|\bvas\b|\bifrs\b|thông tư 200|thông tư 133|\btt ?200\b|\btt ?133\b|\bgaap\b")
kn("KT_CONG_NO", "Quản lý công nợ", "CHUYEN_MON", kt, r"công nợ|accounts? payable|accounts? receivable|đối chiếu nợ")
kn("KT_GIA_THANH", "Kế toán giá thành, chi phí", "CHUYEN_MON", kt, r"giá thành|cost accounting|tính giá|kiểm soát chi phí")
kn("KT_KIEM_SOAT", "Kiểm toán, kiểm soát nội bộ", "CHUYEN_MON", kt, r"kiểm toán|\baudit|kiểm soát nội bộ|internal control")
kn("KT_CHUNG_CHI", "Chứng chỉ nghề (CPA, ACCA, CMA…)", "CHUNG_CHI", kt,
   r"\bcpa\b|\bacca\b|\bcma\b|\bcfa\b|chứng chỉ kế toán trưởng|chứng chỉ hành nghề")

# ---------------- Marketing ----------------
mk = ["MARKETING"]
kn("MK_DIGITAL", "Digital marketing", "CHUYEN_MON", mk, r"digital marketing|marketing online|online marketing|tiếp thị số|tiếp thị trực tuyến")
kn("MK_ADS", "Chạy quảng cáo (Facebook/Google/TikTok Ads)", "CHUYEN_MON", mk,
   r"facebook ads|google ads|tiktok ads|meta ads|\bads\b|adwords|chạy quảng cáo|quảng cáo trả phí|\bppc\b|performance marketing")
kn("MK_SEO", "SEO / SEM", "CHUYEN_MON", mk, r"\bseo\b|\bsem\b|tối ưu công cụ tìm kiếm|search engine|ahrefs|semrush|search console")
kn("MK_CONTENT", "Viết nội dung, kịch bản", "CHUYEN_MON", ["MARKETING", "THIET_KE"],
   r"content|copywrit|viết bài|biên tập nội dung|sản xuất nội dung|viết kịch bản|kịch bản video|storytelling")
kn("MK_SOCIAL", "Mạng xã hội (Facebook, TikTok, Zalo…)", "CHUYEN_MON", mk,
   r"social media|mạng xã hội|fanpage|tiktok|facebook|instagram|youtube|zalo|linkedin")
kn("MK_TMDT", "Thương mại điện tử (Shopee, Lazada…)", "CHUYEN_MON", mk,
   r"thương mại điện tử|\btmđt\b|shopee|lazada|\btiki\b|tiktok shop|e-?commerce|sàn tmđt")
kn("MK_NGHIEN_CUU", "Nghiên cứu thị trường, khách hàng", "CHUYEN_MON", mk,
   r"nghiên cứu thị trường|market research|phân tích đối thủ|khảo sát thị trường|insight|hành vi khách hàng|chân dung khách hàng")
kn("MK_THUONG_HIEU", "Xây dựng thương hiệu", "CHUYEN_MON", mk, r"xây dựng thương hiệu|phát triển thương hiệu|quản lý thương hiệu|định vị thương hiệu|branding|brand (manager|management|awareness|strategy)")
kn("MK_DO_LUONG", "Đo lường hiệu quả (Google Analytics, ROI…)", "CHUYEN_MON", mk,
   r"google analytics|\bga4\b|tag manager|đo lường hiệu quả|\broi\b|\broas\b|\bctr\b|\bcpc\b|\bcpm\b|conversion rate|tỷ lệ chuyển đổi")
kn("MK_CRM", "CRM, email marketing", "CONG_CU", mk, r"\bcrm\b|email marketing|hubspot|salesforce|marketing automation")
kn("MK_KOL", "Làm việc với KOL/KOC, influencer", "CHUYEN_MON", mk, r"\bkols?\b|\bkocs?\b|influencer|booking")
kn("MK_SU_KIEN", "Tổ chức sự kiện, PR", "CHUYEN_MON", mk, r"tổ chức sự kiện|\bevents?\b|activation|\bpr\b|quan hệ công chúng|báo chí")

# ---------------- Công nghệ thông tin ----------------
it = ["CNTT"]; itdl = ["CNTT", "DU_LIEU"]
kn("IT_JAVA", "Java / Spring", "CONG_CU", it, r"\bjava\b|spring|kotlin")
kn("IT_JS", "JavaScript / TypeScript / Node.js", "CONG_CU", it, r"javascript|typescript|\bjs\b|node\.?js|nodejs")
kn("IT_FRONTEND", "Frontend (React, Angular, Vue, HTML/CSS)", "CONG_CU", ["CNTT", "THIET_KE"], r"\breact|angular|\bvue|next\.?js|\bhtml|\bcss|front-?end")
kn("IT_DOTNET", ".NET / C#", "CONG_CU", it, r"\.net\b|c#|asp\.net|dotnet")
kn("IT_PHP", "PHP / Laravel / WordPress", "CONG_CU", it, r"\bphp\b|laravel|wordpress|codeigniter")
kn("IT_CPP_GO", "C/C++, Go, Rust", "CONG_CU", it, r"c\+\+|golang|\brust\b")
kn("IT_MOBILE", "Lập trình di động (Android, iOS, Flutter)", "CONG_CU", it, r"android|\bios\b|swift|flutter|react native|mobile app")
kn("IT_CSDL", "Cơ sở dữ liệu (MySQL, MongoDB…)", "CHUYEN_MON", itdl,
   r"cơ sở dữ liệu|database|mongodb|redis|nosql|elasticsearch|mysql|postgres|sql server")
kn("IT_CLOUD", "Điện toán đám mây (AWS, Azure, GCP)", "CONG_CU", itdl, r"\baws\b|azure|\bgcp\b|google cloud|\bcloud\b|điện toán đám mây")
kn("IT_DEVOPS", "DevOps (Docker, Kubernetes, CI/CD, Linux)", "CONG_CU", it, r"docker|kubernetes|\bk8s\b|ci/cd|jenkins|devops|linux")
kn("IT_GIT", "Quản lý mã nguồn (Git)", "CONG_CU", itdl, r"\bgit\b|github|gitlab|bitbucket|\bsvn\b")
kn("IT_TEST", "Kiểm thử phần mềm", "CHUYEN_MON", it, r"kiểm thử|testing|test cases?|selenium|automation test|unit test|\btester\b")
kn("IT_AGILE", "Agile / Scrum / Jira", "CHUYEN_MON", itdl, r"agile|scrum|kanban|\bjira\b")
kn("IT_API", "API, microservice", "CHUYEN_MON", it, r"\bapis?\b|restful|microservices?|graphql|rabbitmq|message queue")
kn("IT_BAO_MAT", "Bảo mật, an ninh mạng", "CHUYEN_MON", it, r"bảo mật|security|an ninh mạng|owasp|pentest")
kn("IT_MANG", "Mạng máy tính, máy chủ", "CHUYEN_MON", it,
   r"mạng máy tính|network|\blan\b|\bwan\b|ccna|firewall|tường lửa|máy chủ|\bservers?\b|hệ thống mạng")
kn("IT_THUAT_TOAN", "Thuật toán, cấu trúc dữ liệu, OOP", "CHUYEN_MON", it,
   r"thuật toán|cấu trúc dữ liệu|algorithms?|data structures?|\boop\b|hướng đối tượng|design patterns?")

# ---------------- Phân tích dữ liệu – AI ----------------
dl = ["DU_LIEU"]
kn("DL_THONG_KE", "Thống kê", "CHUYEN_MON", dl, r"thống kê|statistic|hồi quy|regression|kiểm định|a/b test|xác suất")
kn("DL_ML", "Học máy / mô hình dự báo", "SO_AI", ["DU_LIEU", "CNTT"],
   r"machine learning|học máy|deep learning|học sâu|mô hình dự báo|predictive|tensorflow|pytorch|scikit|\bnlp\b|computer vision|xử lý ngôn ngữ tự nhiên")
kn("DL_BIGDATA", "Dữ liệu lớn (Spark, Hadoop, Kafka…)", "CONG_CU", itdl,
   r"big data|dữ liệu lớn|\bspark\b|hadoop|\bhive\b|kafka|airflow|databricks|snowflake|bigquery")
kn("DL_ETL", "ETL, kho dữ liệu", "CHUYEN_MON", itdl, r"\betl\b|data warehouse|kho dữ liệu|data pipelines?|data model|mô hình hóa dữ liệu|\bdbt\b")
kn("DL_BA", "Phân tích yêu cầu (BRD, user story, UML…)", "CHUYEN_MON", itdl,
   r"\bbrd\b|\bsrs\b|user stor|use cases?|\buml\b|\bbpmn\b|đặc tả yêu cầu|phân tích yêu cầu|business requirements?|requirement analysis|\bvisio\b|draw\.io|lucidchart")

# ---------------- Thiết kế đồ họa ----------------
tk = ["THIET_KE"]; tkmk = ["THIET_KE", "MARKETING"]
kn("TK_PHOTOSHOP", "Photoshop / Lightroom", "CONG_CU", tkmk, r"photoshop|\bps\b|lightroom")
kn("TK_ILLUSTRATOR", "Illustrator / CorelDRAW / InDesign", "CONG_CU", tk, r"illustrator|coreldraw|\bcorel\b|indesign")
kn("TK_FIGMA", "Figma / Adobe XD", "CONG_CU", ["THIET_KE", "CNTT", "DU_LIEU"], r"figma|adobe xd|\bsketch\b")
kn("TK_CANVA", "Canva / CapCut", "CONG_CU", tkmk, r"canva|capcut")
kn("TK_VIDEO", "Dựng video, motion (Premiere, After Effects)", "CONG_CU", tkmk,
   r"premiere|after effects?|final cut|davinci|motion graphics?|dựng video|edit video|chỉnh sửa video")
kn("TK_3D", "Đồ họa 3D (3ds Max, Blender, SketchUp)", "CONG_CU", ["THIET_KE", "XAY_DUNG"],
   r"3ds ?max|blender|sketchup|cinema 4d|\bc4d\b|\bmaya\b|zbrush|\b3d\b")
kn("TK_UIUX", "Thiết kế UI/UX", "CHUYEN_MON", ["THIET_KE", "CNTT"],
   r"ui/ux|\bui\b|\bux\b|user experience|trải nghiệm người dùng|wireframe|prototype")
kn("TK_MY_THUAT", "Mỹ thuật: bố cục, màu sắc, typography", "CHUYEN_MON", tk,
   r"bố cục|màu sắc|typography|thẩm mỹ|mỹ thuật|vẽ tay|phác thảo|hội họa|\bfonts?\b")
kn("TK_NHAN_DIEN", "Nhận diện thương hiệu, logo", "CHUYEN_MON", tk, r"nhận diện thương hiệu|brand identity|\blogo|bộ nhận diện")
kn("TK_IN_AN", "In ấn, bao bì", "CHUYEN_MON", tk, r"in ấn|kỹ thuật in|file in|bao bì|packaging|offset")

# ---------------- Kỹ sư xây dựng ----------------
xd = ["XAY_DUNG"]; xdd = ["XAY_DUNG", "KS_DIEN"]
kn("XD_AUTOCAD", "AutoCAD", "CONG_CU", xdd + ["THIET_KE"], r"autocad|\bcad\b")
kn("XD_BIM", "Revit / BIM / Tekla", "CONG_CU", xdd, r"revit|\bbim\b|navisworks|tekla")
kn("XD_KET_CAU", "Tính toán kết cấu (SAP2000, ETABS…)", "CHUYEN_MON", xd, r"sap ?2000|etabs|\bmidas\b|kết cấu|\bsafe\b(?! (and|working|work|environment|place))")
kn("XD_DU_TOAN", "Dự toán, bóc khối lượng", "CHUYEN_MON", xd, r"dự toán|bóc (tách )?khối lượng|\bqs\b|định mức|đơn giá|\bg8\b")
kn("XD_BAN_VE", "Đọc/triển khai bản vẽ", "CHUYEN_MON", xdd, r"bản vẽ|shop ?drawing|hồ sơ thiết kế")
kn("XD_THI_CONG", "Giám sát thi công, nghiệm thu", "CHUYEN_MON", xdd,
   r"giám sát thi công|biện pháp thi công|tiến độ thi công|quản lý thi công|nghiệm thu|hoàn công|thi công")
kn("XD_AN_TOAN", "An toàn lao động, PCCC", "CHUYEN_MON", xdd, r"an toàn lao động|\bhse\b|an toàn công trình|\bpccc\b|phòng cháy")
kn("XD_TIEU_CHUAN", "Tiêu chuẩn, quy chuẩn (TCVN, QCVN)", "CHUYEN_MON", xdd, r"\btcvn\b|\bqcvn\b|tiêu chuẩn (xây dựng|kỹ thuật|thiết kế|việt nam|iec|ieee|ansi)|quy chuẩn|luật xây dựng")
kn("XD_TRAC_DIA", "Trắc địa", "CHUYEN_MON", xd, r"trắc địa|trắc đạc|toàn đạc|thủy bình")

# ---------------- Kỹ sư điện – điện tử – tự động hóa ----------------
di = ["KS_DIEN"]
kn("DI_PLC", "Lập trình PLC (Siemens, Mitsubishi…)", "CONG_CU", di, r"\bplc\b|tia portal|step ?7|gx works|\bomron\b")
kn("DI_SCADA", "SCADA / HMI", "CONG_CU", di, r"scada|\bhmi\b|wincc|\bdcs\b")
kn("DI_TU_DIEN", "Thiết kế tủ điện, sơ đồ mạch", "CHUYEN_MON", di, r"tủ điện|sơ đồ điện|mạch điện|eplan|autocad electrical|bản vẽ điện")
kn("DI_CONG_NGHIEP", "Điện công nghiệp, biến tần, trạm", "CHUYEN_MON", di,
   r"điện công nghiệp|biến tần|inverter|động cơ điện|\bmotors?\b|điện động lực|trung thế|hạ thế|cao thế|trạm biến áp")
kn("DI_NHUNG", "Điện tử, lập trình nhúng (vi điều khiển, PCB)", "CHUYEN_MON", di,
   r"vi điều khiển|nhúng|embedded|arduino|stm32|esp32|raspberry|\bpcb\b|altium|mạch in")
kn("DI_ROBOT", "Robot, cảm biến, khí nén", "CHUYEN_MON", di, r"robot|servo|cảm biến|sensors?|khí nén|pneumatic")
kn("DI_DIEN_NHE", "Hệ thống điện nhẹ (camera, báo cháy, BMS)", "CHUYEN_MON", di, r"điện nhẹ|camera|access control|\bbms\b|\belv\b|báo cháy")
kn("DI_MATLAB", "MATLAB / Simulink / LabVIEW", "CONG_CU", di, r"matlab|simulink|labview")
kn("DI_PM_TINH_TOAN", "Phần mềm tính toán điện (ETAP, Dialux, PVsyst)", "CONG_CU", di, r"\betap\b|dialux|pvsyst|ecodial|simaris|relux")
kn("DI_NANG_LUONG", "Năng lượng tái tạo (điện mặt trời…)", "CHUYEN_MON", di, r"năng lượng mặt trời|điện mặt trời|solar|năng lượng tái tạo|điện gió")

def ap_dung(k, nghe):
    return k["ap_dung"] == ALL or nghe in k["ap_dung"]

if __name__ == "__main__":
    import csv, re, sys
    ma = [k["ma"] for k in K]; assert len(ma) == len(set(ma)), "trùng mã"
    for k in K: re.compile(k["mau"])
    out = sys.argv[1] if len(sys.argv) > 1 else "b3_danh_muc_ky_nang.csv"
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["ma_ky_nang", "ten_hien_thi", "nhom", "ap_dung_cho_nghe", "bieu_thuc"])
        for k in K: w.writerow([k["ma"], k["ten"], k["nhom"], "Tất cả" if k["ap_dung"] == ALL else ", ".join(k["ap_dung"]), k["mau"]])
    print(len(K), "kỹ năng;", {n: sum(ap_dung(k, n) for k in K) for n in NGHE_CHON})
