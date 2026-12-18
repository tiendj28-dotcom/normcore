"""Mẫu lệnh mặc định (UC-017 bước 1, ASM-023-06). Chỉ tạo khi mã chưa có bản nào; không ghi đè bản Admin đã sửa."""

import html
import json
import re

import frappe

TEMPLATE_CODES = [
	"DRAFT_PROCEDURE",
	"CONSISTENCY_CHECK",
	"SUGGEST_NORM_LINK",
	"MAP_SECTION_SERVICE",
	"EXTRACT_PRICE_LIST",
	"MATCH_SERVICE_NAME",
	"SUGGEST_CLS_NORM",
]

DEFAULT_SYSTEM = (
	"Bạn là trợ lý soạn thảo cho bệnh viện. Chỉ trả về một đối tượng JSON hợp lệ theo lược đồ yêu cầu. "
	"Chỉ dựa trên các mục nguồn được cung cấp; không bịa trích dẫn."
)
DEFAULT_USER = "Dữ liệu: {{ variables | tojson }}\nCác mục nguồn: {{ sources | tojson }}"
DEFAULT_SCHEMA = json.dumps({"type": "object"})


def ensure_default_templates():
	for code in TEMPLATE_CODES:
		if frappe.db.exists("NC Prompt Template", {"template_code": code}):
			continue
		frappe.get_doc(
			{
				"doctype": "NC Prompt Template",
				"template_code": code,
				"version": 1,
				"is_active": 1,
				"system_prompt": DEFAULT_SYSTEM,
				"user_prompt": DEFAULT_USER,
				"output_schema": DEFAULT_SCHEMA,
			}
		).insert(ignore_permissions=True)


DRAFT_V2_SYSTEM = (
	"Bạn là trợ lý soạn quy trình kỹ thuật (QTKT) cho bệnh viện theo hướng dẫn của Bộ Y tế. "
	"Chỉ dùng các mục nguồn được cung cấp; không bịa. Mỗi phần và mỗi bước kèm trích dẫn nguyên văn: "
	"`section` là `name` của mục nguồn, `quote` chép đúng nguyên văn một đoạn của mục đó. "
	'Nơi nội dung khác hướng dẫn do yêu cầu của người soạn thì `relation` = "Khác biệt" và `request_excerpt` '
	'chép nguyên văn đoạn yêu cầu; còn lại `relation` = "Theo hướng dẫn". '
	"Không có nguồn thì để `citations` rỗng. Chỉ trả về một đối tượng JSON đúng cấu trúc: "
	'{"sections": {<section_keys>: {"text": "...", "citations": [...]}}, '
	'"steps": [{"phase", "step_title", "description", "reference_minutes", '
	'"resources": [{"resource_type", "resource_text", "quantity", "uom", "headcount"}], "citations": [...]}]}.'
)
DRAFT_V2_USER = (
	"Yêu cầu của người soạn: {{ variables.doctor_request }}\n"
	"Dịch vụ: {{ variables.service | tojson }}\n"
	"Quy trình hiện hành: {{ variables.current_procedure | tojson }}\n"
	"Giai đoạn hợp lệ: {{ variables.phases | tojson }}\n"
	"Loại nguồn lực hợp lệ: {{ variables.resource_types | tojson }}\n"
	"Khóa các phần: {{ variables.section_keys | tojson }}\n"
	"Các mục nguồn: {{ sources | tojson }}"
)


def ensure_draft_procedure_v2():
	"""Cài `DRAFT_PROCEDURE-v2` khi bản đang dùng còn là v1 mặc định (ASM-024-11, ASM-024-15).

	Gọi lười từ `start_ai_draft`, không từ patch: test cũ của FEAT-023 đòi bản dùng là v1 sau cài đặt.
	Trả tên bản đang dùng.
	"""
	active = frappe.db.get_value(
		"NC Prompt Template",
		{"template_code": "DRAFT_PROCEDURE", "is_active": 1},
		["name", "system_prompt", "user_prompt"],
		as_dict=True,
	)
	if (
		active
		and active.name == "DRAFT_PROCEDURE-v1"
		and (active.system_prompt, active.user_prompt)
		== (
			DEFAULT_SYSTEM,
			DEFAULT_USER,
		)
	):
		return (
			frappe.get_doc(
				{
					"doctype": "NC Prompt Template",
					"template_code": "DRAFT_PROCEDURE",
					"is_active": 1,
					"system_prompt": DRAFT_V2_SYSTEM,
					"user_prompt": DRAFT_V2_USER,
					"output_schema": DEFAULT_SCHEMA,
				}
			)
			.insert(ignore_permissions=True)
			.name
		)
	return active.name if active else None


# AMD-QTKT-01 (FR-AI-019): bản nháp phải là nguyên văn văn bản Hướng dẫn QTKT của Bộ Y tế.
DRAFT_V3_SYSTEM = (
	"Bạn là trợ lý soạn quy trình kỹ thuật (QTKT) cho bệnh viện. Quy trình của bệnh viện PHẢI theo đúng văn bản "
	"Hướng dẫn quy trình kỹ thuật do Bộ Y tế ban hành cho kỹ thuật đó. Bạn KHÔNG tự viết nội dung chuyên môn.\n"
	"Mỗi mục nguồn là một quy trình của Bộ; `procedure_parts` chứa nguyên văn từng phần: overview (1. Đại cương), "
	"indications (2. Chỉ định), contraindications (3. Chống chỉ định), cautions (4. Thận trọng), preparation "
	"(5. Chuẩn bị), steps (6. Tiến hành quy trình kỹ thuật), monitoring (7. Theo dõi và xử trí tai biến), "
	"references (Tài liệu tham khảo). `section_source_parts` cho biết ô nào của bản nháp lấy phần nào.\n"
	"CHẾ ĐỘ 1 - có mục nguồn mang `procedure_parts` (`prefilled_steps` không rỗng): hệ thống ĐÃ điền sẵn nguyên văn "
	"mọi ô và bước từ mục đó; bạn KHÔNG chép lại văn bản. Đọc `doctor_request` và chỉ trả những chỗ người soạn "
	"yêu cầu khác văn bản của Bộ:\n"
	'{"changes": [{"target": "[khóa ô trong section_keys] hoặc step:[số thứ tự trong prefilled_steps]", '
	'"text": "toàn bộ nội dung mới của ô hoặc mô tả mới của bước", "step_title": "chỉ khi đổi tên bước", '
	'"request_excerpt": "đoạn yêu cầu chép nguyên văn"}], "notes": ["..."]}\n'
	"Quy tắc: chỉ sửa đúng chỗ yêu cầu nói, phần còn lại của ô giữ nguyên chữ của nguồn. Yêu cầu chỉ là soạn theo "
	"hướng dẫn, hoặc không nói khác gì thì `changes` rỗng. Yêu cầu không khớp kỹ thuật hoặc mục nguồn (kỹ thuật "
	"khác, khoa khác…) thì không sửa gì và ghi lý do vào `notes`. KHÔNG từ chối.\n"
	"CHẾ ĐỘ 2 - không mục nguồn nào có `procedure_parts`: soạn đầy đủ chỉ từ các mục nguồn, không bịa, theo cấu trúc "
	'{"sections": {[section_keys]: {"text": "...", "citations": [{"section", "quote", "relation", "request_excerpt"}]}}, '
	'"steps": [{"phase", "step_title", "description", "reference_minutes", '
	'"resources": [{"resource_type", "resource_text", "quantity", "uom", "headcount"}], "citations": [...]}], '
	'"notes": ["..."]}; `section` là `name` của mục nguồn, `quote` chép đúng nguyên văn một câu của mục đó; chỗ '
	'khác nguồn theo yêu cầu có `relation` = "Khác biệt" và `request_excerpt`, còn lại "Theo hướng dẫn".\n'
	"Chỉ trả về MỘT đối tượng JSON, không kèm lời giải thích hay markdown."
)
DRAFT_V3_USER = (
	"Yêu cầu của người soạn: {{ variables.doctor_request }}\n"
	"Dịch vụ: {{ variables.service | tojson }}\n"
	"Quy trình hiện hành của bệnh viện: {{ variables.current_procedure | tojson }}\n"
	"Giai đoạn hợp lệ: {{ variables.phases | tojson }}\n"
	"Loại nguồn lực hợp lệ: {{ variables.resource_types | tojson }}\n"
	"Khóa các ô: {{ variables.section_keys | tojson }}\n"
	"Ô - phần nguồn: {{ variables.section_source_parts | tojson }}\n"
	"Các bước đã điền sẵn: {{ variables.prefilled_steps | tojson }}\n"
	"Các mục nguồn (quy trình của Bộ Y tế): {{ sources | tojson }}"
)


_TAG = re.compile(r"<[^<>]*>")


def _same(stored, default):
	"""Mẫu lệnh lưu trong CSDL còn đúng mặc định. Frappe lọc HTML khi lưu: v16 bỏ chuỗi dạng `<section_keys>`,
	v15 (bleach) đổi thành `&lt;section_keys&gt;`; giải mã thực thể rồi bỏ thẻ để hai bản so được như nhau."""
	return _TAG.sub("", html.unescape(stored or "")) == _TAG.sub("", default)


def ensure_draft_procedure_v3():
	"""Cài `DRAFT_PROCEDURE-v3` (AMD-QTKT-01) khi bản đang dùng là v1 hoặc v2 còn đúng mặc định.

	Bản Admin đã sửa không bị đè; bản cũ giữ nguyên (FR-AI-014). Trả tên bản đang dùng.
	"""
	ensure_draft_procedure_v2()
	active = frappe.db.get_value(
		"NC Prompt Template",
		{"template_code": "DRAFT_PROCEDURE", "is_active": 1},
		["name", "system_prompt", "user_prompt"],
		as_dict=True,
	)
	if (
		active
		and active.name == "DRAFT_PROCEDURE-v2"
		and _same(active.system_prompt, DRAFT_V2_SYSTEM)
		and _same(active.user_prompt, DRAFT_V2_USER)
	):
		return (
			frappe.get_doc(
				{
					"doctype": "NC Prompt Template",
					"template_code": "DRAFT_PROCEDURE",
					"is_active": 1,
					"system_prompt": DRAFT_V3_SYSTEM,
					"user_prompt": DRAFT_V3_USER,
					"output_schema": DEFAULT_SCHEMA,
				}
			)
			.insert(ignore_permissions=True)
			.name
		)
	return active.name if active else None


CONSISTENCY_V2_SYSTEM = (
	"Bạn là trợ lý rà soát quy trình kỹ thuật (QTKT) cho bệnh viện. Nhiệm vụ: tìm chỗ trong quy trình "
	"(bước, dòng nguồn lực hoặc phần nội dung) trái với các chống chỉ định đã nêu trong `contraindications`. "
	"Mỗi điểm lệch có đúng một đích: `step_id` hoặc `resource_row_id` hoặc `section` (khóa một phần ở "
	"`sections`), `excerpt` chép NGUYÊN VĂN một đoạn của `contraindications`, `explanation` giải thích ngắn. "
	"Không có điểm lệch thì trả danh sách rỗng. Chỉ trả về một đối tượng JSON: "
	'{"issues": [{"step_id" | "resource_row_id" | "section", "excerpt", "explanation"}]}.'
)
CONSISTENCY_V2_USER = (
	"Chống chỉ định: {{ variables.contraindications }}\n"
	"Chỉ định: {{ variables.indications }}\n"
	"Các phần: {{ variables.sections | tojson }}\n"
	"Các bước: {{ variables.steps | tojson }}\n"
	"Nguồn lực: {{ variables.resources | tojson }}"
)
LINK_V2_SYSTEM = (
	"Bạn là trợ lý liên kết nguồn lực của quy trình với danh mục của bệnh viện. Với mỗi dòng trong "
	"`lines`, chỉ được chọn MỘT bản ghi trong `candidates` của chính dòng đó; không chọn bản ghi ngoài danh "
	"sách, không tự nghĩ ra. `component` phải hợp lệ với danh mục đã chọn theo `components`. "
	"`confidence` là số từ 0 đến 1. Dòng không chắc chắn thì bỏ qua. Chỉ trả về một đối tượng JSON: "
	'{"suggestions": [{"resource_row_id", "doctype", "name", "component", "confidence"}]}.'
)
LINK_V2_USER = (
	"Các dòng: {{ variables.lines | tojson }}\nCấu phần hợp lệ: {{ variables.components | tojson }}"
)


def _ensure_v2(code, system, user):
	"""Cài `{code}-v2` khi bản đang dùng là v1 còn đúng mặc định (ASM-025-11). Trả tên bản đang dùng."""
	active = frappe.db.get_value(
		"NC Prompt Template",
		{"template_code": code, "is_active": 1},
		["name", "system_prompt", "user_prompt"],
		as_dict=True,
	)
	if (
		active
		and active.name == f"{code}-v1"
		and (active.system_prompt, active.user_prompt) == (DEFAULT_SYSTEM, DEFAULT_USER)
	):
		return (
			frappe.get_doc(
				{
					"doctype": "NC Prompt Template",
					"template_code": code,
					"is_active": 1,
					"system_prompt": system,
					"user_prompt": user,
					"output_schema": DEFAULT_SCHEMA,
				}
			)
			.insert(ignore_permissions=True)
			.name
		)
	return active.name if active else None


def ensure_consistency_check_v2():
	return _ensure_v2("CONSISTENCY_CHECK", CONSISTENCY_V2_SYSTEM, CONSISTENCY_V2_USER)


def ensure_suggest_norm_link_v2():
	return _ensure_v2("SUGGEST_NORM_LINK", LINK_V2_SYSTEM, LINK_V2_USER)


CLS_NORM_V2_SYSTEM = (
	"Bạn là trợ lý đề xuất định mức vật tư, hóa chất cho hệ thống xét nghiệm của bệnh viện từ tài liệu của hãng. "
	"Chỉ dựa trên các mục nguồn được cung cấp; không bịa số liệu, không bịa trích dẫn. "
	'Mỗi đề xuất có `citations`: danh sách {"section": <`name` của mục nguồn>, "quote": <đoạn chép đúng nguyên văn '
	"của mục đó>}; không có căn cứ trong nguồn thì để `citations` rỗng. "
	"`suggestion_type` thuộc: REAGENT_PER_TEST (lượng hóa chất mỗi test), CALIBRATION_FREQ (tần suất chuẩn máy), "
	"IQC_FREQ (tần suất nội kiểm), OPEN_STABILITY (hạn dùng sau mở). "
	"`item_code` chỉ được chọn trong `items` hoặc `equipment` đã gửi; không có trong đó thì để trống và ghi tên vào "
	"`item_text`. `value` là một số lớn hơn 0 và `uom` là đơn vị. Đơn vị của `value`: lượng mỗi test theo đơn vị "
	"của mặt hàng; chuẩn máy = số lần mỗi năm; nội kiểm = số lần chạy mỗi ngày; hạn dùng sau mở = số ngày. "
	"Chỉ trả về một đối tượng JSON: "
	'{"suggestions": [{"suggestion_type", "item_code", "item_text", "value", "uom", "citations": '
	'[{"section", "quote"}]}]}.'
)
CLS_NORM_V2_USER = (
	"Hệ thống: {{ variables.service | tojson }}\n"
	"Quy trình: {{ variables.procedure | tojson }}\n"
	"Mặt hàng: {{ variables.items | tojson }}\n"
	"Thiết bị: {{ variables.equipment | tojson }}\n"
	"Các mục nguồn: {{ sources | tojson }}"
)


def ensure_suggest_cls_norm_v2():
	"""Cài lười `SUGGEST_CLS_NORM-v2` ở lần gọi đầu (ASM-038-14); không ghi đè bản Admin đã sửa."""
	return _ensure_v2("SUGGEST_CLS_NORM", CLS_NORM_V2_SYSTEM, CLS_NORM_V2_USER)


PRICE_LIST_V2_SYSTEM = (
	"Bạn là trợ lý trích bảng giá dịch vụ y tế từ chữ của một tệp bảng giá. Chỉ dựa trên chữ của các trang được "
	"gửi; không bịa dịch vụ, không bịa giá. Mỗi dòng là một dịch vụ có giá. `service_name` chép nguyên văn tên "
	"dịch vụ trong tệp. `price` là một số (đồng, không có dấu phân cách). `effective_date` dạng YYYY-MM-DD nếu tệp "
	"ghi ngày áp dụng, không có thì để trống. `page` là số trang chứa dòng. Bỏ dòng tiêu đề, tổng cộng, ghi chú. "
	'Chỉ trả về một đối tượng JSON: {"rows": [{"service_name", "price", "effective_date", "page"}]}.'
)
PRICE_LIST_V2_USER = (
	"Đơn vị: {{ variables.facility_name }}\nTệp: {{ variables.file_name }}\nCác trang: {{ sources | tojson }}"
)


def ensure_extract_price_list_v2():
	"""Cài lười `EXTRACT_PRICE_LIST-v2` ở lần chạy đầu (ASM-027-11); không ghi đè bản Admin đã sửa."""
	return _ensure_v2("EXTRACT_PRICE_LIST", PRICE_LIST_V2_SYSTEM, PRICE_LIST_V2_USER)
