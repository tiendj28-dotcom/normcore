<template>
	<NcScreen :title="title" :sub="sub" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section v-if="!id" class="card" style="flex:1 1 560px">
			<h2>{{ __("Chọn bộ định mức") }}</h2>
			<div class="tbar">
				<label>{{ __("Tìm") }}<input v-model="q" type="search" :placeholder="__('Tên dịch vụ, khoa hoặc mã')" /></label>
				<label>{{ __("Trạng thái") }}<select v-model="fState"><option value="">{{ __("Tất cả") }}</option><option v-for="s in STATES" :key="s" :value="s">{{ s }}</option></select></label>
				<label>{{ __("Khoa") }}<select v-model="fDept"><option value="">{{ __("Tất cả") }}</option><option v-for="x in depts" :key="x[0]" :value="x[0]">{{ x[1] }}</option></select></label>
				<label v-if="systems.length">{{ __("Hệ thống xét nghiệm") }}<select v-model="fSystem"><option value="">{{ __("Tất cả") }}</option><option v-for="x in systems" :key="x" :value="x">{{ x }}</option></select></label>
				<label><input v-model="fUpdate" type="checkbox" /> {{ __("Chỉ bộ cần cập nhật theo quy trình mới") }}</label>
			</div>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Dịch vụ") }}</th><th>{{ __("Khoa") }}</th><th v-if="systems.length">{{ __("Hệ thống") }}</th><th class="num">{{ __("Phiên bản") }}</th><th>{{ __("Trạng thái") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="r in page" :key="r.name"><td><NcName :name="r.technical_service_label" :code="r.name" /></td><td>{{ r.department_label || r.department }}</td><td v-if="systems.length">{{ r.test_system || "—" }}</td><td class="num">{{ r.version_no }}</td><td><span class="tag" :class="r.status === 'Đã khóa' ? 'p' : ''">{{ r.status }}</span> <span v-if="r.needs_update" class="tag w">{{ __("Cần cập nhật") }}</span></td>
							<td><a class="b s" :href="'#' + screen + '/' + encodeURIComponent(r.name)">{{ __("Mở") }}</a></td></tr>
						<tr v-if="!list.length"><td :colspan="systems.length ? 6 : 5" class="mut">{{ __("Không có bộ định mức nào.") }}</td></tr>
					</tbody>
				</table>
			</div>
			<NcPager :start="start" :total="list.length" @go="start = $event" />
		</section>
		<section v-if="!id && !readOnly && !confirmMode" class="card" style="flex:1 1 320px">
			<h2>{{ __("Tạo bộ định mức") }}</h2>
			<p class="mut">{{ __("Lấy bước và nguồn lực từ quy trình đã ban hành.") }}</p>
			<NcPicker v-model="nw.procedure" :fetcher="findProcedure" :title="nw.title" :label="__('Quy trình đã ban hành')" required />
			<label v-if="nw.opt && nw.opt.test_systems.length">{{ __("Hệ thống xét nghiệm") }} *
				<select v-model="nw.system"><option value="">—</option><option v-for="s in nw.opt.test_systems" :key="s.name" :value="s.name">{{ system(s) }}{{ s.open_set ? " · " + __("đang soạn {0}", [s.open_set]) : "" }}</option></select></label>
			<p v-if="nw.opt && nw.opt.template" class="mut">{{ __("Sẽ áp mẫu định mức {0}.", [nw.opt.template]) }}</p>
			<p v-if="note" class="note e" role="alert">{{ note }}</p>
			<button type="button" class="b p" :disabled="busy || !nw.opt || (nw.opt.required && !nw.system)" @click="create">{{ __("Tạo bộ định mức") }}</button>
		</section>
		<section v-else-if="d" class="card" style="flex:1 1 100%">
			<h2><NcName :name="d.doc.technical_service_name" :code="d.doc.name" /> <span class="tag" :class="d.doc.status === 'Đã khóa' ? 'p' : ''">{{ d.doc.status }}</span></h2>
			<p class="mut">{{ d.doc.department_name || d.doc.department }} · v{{ d.doc.version_no }}
				<template v-if="d.doc.test_system"> · <a :href="recordOf('NC Test System', d.doc.test_system)">{{ d.doc.test_system_label }}</a></template>
				<span v-else-if="d.meta.is_paraclinical" class="tag w">{{ __("Chưa gắn hệ thống xét nghiệm") }}</span></p>
			<p class="acts">
				<a :href="recordOf('NC Clinical Procedure', d.doc.procedure)">{{ __("Quy trình nguồn") }} {{ d.doc.procedure }}</a>
				<a v-if="d.doc.newer_procedure" :href="recordOf('NC Clinical Procedure', d.doc.newer_procedure)">{{ __("Quy trình mới") }} {{ d.doc.newer_procedure }}</a>
				<a v-if="d.doc.previous_version" :href="setHref(d.doc.previous_version)">{{ __("Phiên bản trước") }} {{ d.doc.previous_version }}</a>
				<a v-if="d.doc.copied_from" :href="setHref(d.doc.copied_from)">{{ __("Chép từ") }} {{ d.doc.copied_from }}</a>
				<a v-if="d.doc.norm_template" :href="recordOf('NC Norm Template', d.doc.norm_template)">{{ __("Mẫu định mức") }} {{ d.doc.norm_template }}</a>
				<a v-if="extra.qc_plan" :href="recordOf('NC QC Plan', extra.qc_plan)">{{ __("Kế hoạch chất lượng") }}</a>
			</p>
			<p v-if="d.doc.locked_by" class="mut">{{ __("{0} khóa lúc {1}.", [extra.names[d.doc.locked_by] || d.doc.locked_by, ngayGio(d.doc.locked_on)]) }}</p>
			<div v-if="outcome" class="note i" role="status"><b>{{ outcome.title }}</b><ul v-if="outcome.lines.length"><li v-for="(x, i) in outcome.lines" :key="i">{{ x }}</li></ul><a class="b s" :href="setHref(outcome.name)">{{ __("Mở {0}", [outcome.name]) }}</a></div>
			<div v-if="returned" class="note w"><b>{{ returned.text }}</b><p class="mut">{{ returned.by }} · {{ ngayGio(returned.at) }}</p></div>
			<p>{{ __("Tổng chi phí tạm tính") }}: <b>{{ dg(d.summary.total) }}</b>
				<span v-if="d.missing_price_count" class="tag w">{{ __("Chưa gồm {0} dòng thiếu đơn giá", [d.missing_price_count]) }}</span>
				<span v-if="d.deferred_count" class="tag">{{ __("Chưa gồm {0} dòng tính ở lần tính giá", [d.deferred_count]) }}</span></p>
			<p v-if="allLines.some(perCase)" class="mut">{{ __("Dòng Phụ cấp theo ca tính theo mức đang áp dụng, chưa trừ phần ngân sách nhà nước.") }}</p>
			<div v-if="lackRoles" class="note w">{{ __("Dịch vụ hưởng phụ cấp {0} nhưng bộ định mức chưa có dòng Phụ cấp theo ca của vai trò: {1}.", [d.allowance.class_label, d.allowance.missing_roles.join(", ")]) }}
				<template v-if="draft">{{ __("Vai trò không có trong ca thì vẫn thêm dòng rồi loại trừ.") }} <button v-if="canEdit" type="button" class="b s" :disabled="busy" @click="addCase">{{ __("Thêm dòng Phụ cấp theo ca") }}</button></template>
				<template v-else>{{ __("Lần tính giá dùng bộ này không có phụ cấp phẫu thuật, thủ thuật. Bộ đã khóa không sửa được: tạo phiên bản mới, phần mềm tự thêm các dòng còn thiếu.") }} <button v-if="has('new_version') && !confirmMode" type="button" class="b s" :disabled="busy" @click="((versioning = true), (confirmError = ''))">{{ d.doc.open_version ? __("Mở bản nháp đang có") : __("Tạo phiên bản mới") }}</button></template></div>
			<p v-if="d.doc.test_system">{{ __("Hệ số k") }}: <b v-if="d.k_factor">{{ nk(d.k_factor.value) }}</b><span v-if="d.k_factor" class="mut"> · {{ d.k_factor.estimated ? __("ước tính") : __("theo số thực") }} · {{ d.k_factor.costing_run }}</span><span v-else class="mut">{{ __("có sau lần tính giá đầu tiên") }}</span></p>
			<div v-if="canEdit && d.meta.is_paraclinical" class="form-grid">
				<label>{{ __("Số xét nghiệm bình quân trên một ống mẫu") }}<input id="nc-tpt" type="text" inputmode="decimal" :aria-invalid="needTube ? 'true' : 'false'" :value="show(d.doc.tests_per_tube)" @change="saveHead($event.target.value)" /></label>
			</div>
			<p v-else-if="d.doc.test_system">{{ __("Số xét nghiệm bình quân trên một ống mẫu") }}: <b>{{ d.doc.tests_per_tube ? n2(d.doc.tests_per_tube) : "—" }}</b></p>
			<p v-if="needTube" class="note w">{{ __("Có dòng tính theo ống mẫu nên phải nhập số xét nghiệm trên một ống mẫu trước khi xác nhận chuyên môn.") }}</p>
			<p v-if="!d.summary.parameter_set" class="mut">{{ __("Trần hao hụt {0}% (Giả định — chờ xác nhận: chưa có bộ tham số hiệu lực).", [n2(d.wastage_cap)]) }}</p>
			<div class="acts">
				<button type="button" class="b s" :disabled="busy" @click="file('normcore.api.norm.export_norm_set', { name: id })">{{ __("Tải Excel") }}</button>
				<button type="button" class="b s" :disabled="busy" @click="file('normcore.api.export.export_file', { file_type: 'norm_set_pdf', norm_set: id })">{{ __("Tải PDF") }}</button>
				<a v-if="canEdit" class="b s" :href="timeHref">{{ __("Áp kết quả bấm giờ") }}</a>
			</div>
			<div v-if="d.doc.needs_update" class="note w"><b>{{ __("Cần cập nhật theo quy trình mới.") }}</b> <span class="pre">{{ d.doc.step_change_note }}</span>
				<p v-if="compareHref"><a class="b s" :href="compareHref">{{ __("So sánh hai phiên bản quy trình") }}</a></p></div>
			<div v-if="d.doc.status === 'Nháp' && d.doc.previous_version && (removedCount || d.steps_without_lines.length)" class="note w">
				<b>{{ __("Thay đổi từ quy trình mới") }}</b>
				<p v-if="removedCount">{{ __("{0} dòng thuộc bước đã bỏ: gán bước khác, chuyển thành chung cho cả dịch vụ hoặc xóa trước khi xác nhận chuyên môn.", [removedCount]) }}</p>
				<p v-if="d.steps_without_lines.length">{{ __("Bước chưa có dòng nào") }}: <span class="acts"><template v-for="m in d.steps_without_lines" :key="m.step_id"><button v-if="canEdit" type="button" class="b s" @click="addTo(m.step_id)">{{ __("Thêm dòng cho {0}", [m.step_title || m.step_id]) }}</button><span v-else class="tag w">{{ m.step_title }} · {{ m.step_id }}</span></template></span></p>
			</div>
			<div v-if="note" class="note e" role="alert"><p v-for="(x, i) in note.split('\n')" :key="i">{{ x }} <button v-if="lineIn(x)" type="button" class="b s" @click="focusLine(lineIn(x))">{{ __("Tới dòng {0}", [lineIn(x)]) }}</button></p></div>
			<p v-for="w in d.warnings" :key="w.code || w" class="note w">{{ w.message || w }}<template v-if="w.code === 'missing_iqc'"> <a v-if="extra.qc_plan" :href="recordOf('NC QC Plan', extra.qc_plan)">{{ __("Mở kế hoạch chất lượng") }}</a></template></p>
			<p v-for="b in notReady" :key="b" class="note w">{{ b }}</p>
			<p v-for="b in otherBlockers" :key="b" class="note w">{{ b }} <button v-if="lineIn(b)" type="button" class="b s" @click="focusLine(lineIn(b))">{{ __("Tới dòng {0}", [lineIn(b)]) }}</button></p>
			<NormTemplateItems :d="d" @focus="focusLine" />
			<NormMatrix :d="d" @focus="focusLine" />
			<div class="tbar">
				<label>{{ __("Tìm dòng") }}<input v-model="lf.q" type="search" :placeholder="__('Mã dòng hoặc nguồn lực')" /></label>
				<label>{{ __("Thành phần") }}<select v-model="lf.component"><option value="">{{ __("Tất cả") }}</option><option v-for="c in d.options.component" :key="c" :value="c">{{ LABEL[c] || c }}</option></select></label>
				<label v-if="d.meta.is_paraclinical">{{ __("Mức tính chi phí") }}<select v-model="lf.level"><option value="">{{ __("Tất cả") }}</option><option v-for="o in d.options.cost_level" :key="o.value" :value="o.value">{{ o.label }}</option></select></label>
				<label><input v-model="lf.attention" type="checkbox" /> {{ __("Chỉ dòng cần xem lại") }}</label>
				<label><input v-model="lf.excluded" type="checkbox" /> {{ __("Hiện dòng loại trừ") }}</label>
			</div>
			<div class="acts">
				<button type="button" class="b s" @click="toggleAll">{{ __("Thu gọn hoặc mở tất cả bước") }}</button>
				<button type="button" class="b s" :aria-expanded="choosing ? 'true' : 'false'" @click="choosing = !choosing">{{ __("Chọn cột") }}</button>
				<span class="mut">{{ __("Hiện {0} trên {1} dòng", [shownCount, allLines.length]) }}</span>
			</div>
			<fieldset v-if="choosing" class="nc-cols"><legend>{{ __("Cột hiện trong bảng") }}</legend>
				<label v-for="c in optCols" :key="c[0]"><input type="checkbox" :checked="on(c[0])" @change="setCol(c[0], $event.target.checked)" /> {{ c[1] }}</label>
				<button type="button" class="b s" @click="presetCols(false)">{{ __("Cột cần thiết") }}</button><button type="button" class="b s" @click="presetCols(true)">{{ __("Tất cả cột") }}</button>
			</fieldset>
			<div v-if="canConfirm && d.confirmable.length" class="bs">
				<button type="button" class="b" :disabled="busy || !picked.length" @click="confirmLines(picked)">{{ __("Xác nhận các dòng đã chọn ({0})", [picked.length]) }}</button>
				<button type="button" class="b" :disabled="busy" @click="confirmLines(d.confirmable)">{{ __("Xác nhận tất cả ({0})", [d.confirmable.length]) }}</button>
				<span v-if="progress" class="mut" role="status">{{ progress }}</span>
			</div>
			<div v-for="g in groups" :key="g.key">
				<h3><button type="button" class="b s" :aria-expanded="folded[g.key] ? 'false' : 'true'" @click="folded[g.key] = !folded[g.key]">{{ folded[g.key] ? __("Mở") : __("Thu gọn") }}</button> {{ g.title }} <small v-if="g.step_id" class="mut">{{ g.step_id }}</small> <span class="mut">· {{ g.total == null ? "—" : dg(g.total) }} · {{ __("{0} dòng", [g.shown.length]) }}</span></h3>
				<div v-if="!folded[g.key]" class="tw"><table class="t">
					<thead><tr><th>{{ __("Nguồn lực") }}</th><th v-if="on('level')">{{ __("Mức tính") }}</th><th v-if="on('k')">{{ __("Nhân k") }}</th><th v-if="on('hospital')" class="num">{{ __("Định mức bệnh viện") }}</th><th v-if="on('authority')" class="num">{{ __("Định mức ban hành") }}</th><th class="num">{{ __("Định mức áp dụng") }}</th><th v-if="on('wastage')" class="num">{{ __("Hao hụt (%)") }}</th><th v-if="on('basis')">{{ __("Căn cứ") }}</th><th v-if="on('rate')" class="num">{{ __("Đơn giá") }}</th><th class="num">{{ __("Thành tiền") }}</th><th>{{ __("Xác nhận") }}</th><th></th></tr></thead>
					<tbody>
						<template v-for="l in g.shown" :key="l.line_id">
							<tr :id="'nl-' + l.line_id" :class="{ wa: l.no_price || at === l.line_id }" tabindex="-1">
								<td><label v-if="canConfirm && d.confirmable.includes(l.line_id)"><input v-model="picked" type="checkbox" :value="l.line_id" :aria-label="__('Chọn dòng {0}', [l.line_id])" /> <NcName v-bind="res(l)" /></label><NcName v-else v-bind="res(l)" />
									<small>{{ l.line_id }} · {{ LABEL[l.component] }}<template v-if="l.component === 'LABOR' && !perCase(l) && l.headcount > 1"> · {{ __("{0} người", [l.headcount]) }}</template><template v-if="l.excluded"> · {{ __("Loại trừ") }}: {{ l.exclude_reason }}</template><template v-if="l.template_item && !l.placeholder"> · {{ __("Mẫu") }}: {{ l.template_item }}</template></small>
									<span v-if="l.placeholder" class="tag w">{{ __("Khoản mục bắt buộc, chưa nhập: {0}", [l.template_item]) }}</span>
									<span v-if="l.unlinked && !l.placeholder" class="tag w">{{ __("Chưa liên kết danh mục") }}</span>
									<span v-if="l.ai_suggested" class="tag t">{{ __("Đề xuất AI") }}</span>
									<span v-if="l.step_removed" class="tag e">{{ __("Bước đã bỏ {0}", [l.step_id]) }}</span>
									<span v-if="l.duplicate_of.length" class="tag w">{{ __("Trùng với {0}", [l.duplicate_of.join(", ")]) }}</span>
									<span v-if="l.qc_conflict" class="tag e">{{ __("Đã có trong kế hoạch chất lượng: loại trừ hoặc đổi nguồn lực") }}</span>
									<label v-if="canEdit && l.step_removed">{{ __("Chuyển dòng sang") }}<select :disabled="busy" @change="reassign(l, $event.target.value)"><option value="">{{ __("Chọn bước") }}</option><option v-for="x in d.steps" :key="x.step_id" :value="x.step_id">{{ x.step_id }} · {{ x.step_title }}</option><option value="*">{{ __("Chung cho cả dịch vụ") }}</option></select></label></td>
								<td v-if="on('level')">{{ levelOf(l) }}</td>
								<td v-if="on('k')">{{ +l.apply_k ? __("Có") : "—" }}</td>
								<td v-if="on('hospital')" class="num">{{ q4(l.hospital_qty) }}</td>
								<td v-if="on('authority')" class="num">{{ l.authority_qty ? q4(l.authority_qty) : "—" }}</td>
								<td class="num">{{ q4(l.applied_qty) }} {{ l.uom }}<small v-if="d.meta.is_paraclinical && l.cost_level && l.cost_level !== 'RESULT'"><br />{{ levelOf(l) }}</small><small v-if="!on('hospital') && l.authority_qty && l.applied_qty !== l.hospital_qty"><br />{{ __("bệnh viện {0}", [q4(l.hospital_qty)]) }}</small></td>
								<td v-if="on('wastage')" class="num">{{ l.wastage_rate ? n2(l.wastage_rate) : "—" }} <span v-if="Number(l.wastage_rate) > Number(d.wastage_cap)" class="tag w">{{ __("Vượt trần") }}</span></td>
								<td v-if="on('basis')">{{ l.basis || "—" }}<small v-if="l.basis_ref"><br />{{ l.basis_ref }}</small></td>
								<td v-if="on('rate')" class="num"><span v-if="l.no_price" class="tag w">{{ __("Chưa có đơn giá") }}</span><template v-else>{{ rate(l) }}</template></td>
								<td class="num">{{ l.cost.amount != null ? dg(l.cost.amount) : l.cost.deferred ? __("Tính ở lần tính giá") : l.cost.missing || "—" }}</td>
								<td>
									<template v-if="l.confirmed_by"><span class="tag p">{{ __("Đã xác nhận") }}</span><small><br />{{ extra.names[l.confirmed_by] || l.confirmed_by }} · {{ ngayGio(l.confirmed_on) }}</small></template>
									<button v-else-if="canConfirm && d.confirmable.includes(l.line_id)" type="button" class="b s" :disabled="busy" @click="confirmLines([l.line_id])">{{ __("Xác nhận dòng") }}</button>
									<span v-else class="tag">{{ blockerOf(l) }}</span>
								</td>
								<td class="nw"><div class="acts">
									<button type="button" class="b s" :aria-expanded="detail === l.line_id ? 'true' : 'false'" @click="detail = detail === l.line_id ? '' : l.line_id">{{ __("Chi tiết") }}</button>
									<button v-if="canEdit" type="button" class="b s" :disabled="busy" @click="openForm(g, l)">{{ __("Sửa") }}</button>
									<button v-if="canEdit && (!l.procedure_resource_row || l.step_removed)" type="button" class="b s" :disabled="busy" @click="deleting = l">{{ __("Xóa") }}</button></div></td>
							</tr>
							<tr v-if="detail === l.line_id"><td :colspan="span"><NormLineDetail :line="l" :levels="d.options.cost_level" :paraclinical="!!d.meta.is_paraclinical" :names="extra.names" /></td></tr>
							<tr v-if="form && form.line && form.line.line_id === l.line_id"><td :colspan="span"><NormLineForm v-bind="formProps" :line="l" :busy="busy" :error="formError" @save="saveLine" @cancel="form = null" /></td></tr>
						</template>
						<tr v-if="!g.shown.length"><td :colspan="span" class="mut">{{ g.lines.length ? __("Không có dòng nào khớp bộ lọc.") : __("Chưa có dòng nguồn lực.") }}</td></tr>
					</tbody>
				</table></div>
				<div v-if="form && !form.line && form.group.key === g.key" class="card nc-step-form"><NormLineForm v-bind="formProps" :busy="busy" :error="formError" @save="saveLine" @cancel="form = null" /></div>
				<button v-else-if="canEdit && !g.removed && !folded[g.key]" type="button" class="b s" :disabled="busy" @click="openForm(g, null)">{{ __("Thêm dòng") }}</button>
			</div>
		</section>
		<LinkAi v-if="d && !confirmMode" :key="'l' + id" :norm-set="id" :read-only="readOnly" @changed="refresh" />
		<ClsNormAi v-if="d && d.doc.test_system && !confirmMode" :key="'c' + id" :name="d.doc.test_system" :read-only="readOnly" @changed="refresh" />
		<NcActivity v-if="d" :key="d.doc.modified" doctype="NC Norm Set" :name="d.doc.name" />
		<NcConfirm v-if="versioning" :title="d.doc.open_version ? __('Mở bản nháp đang có') : __('Tạo phiên bản mới')" :ok-label="d.doc.open_version ? __('Mở bản nháp') : __('Tạo phiên bản mới')" :identity="{ name: d.doc.technical_service_name, code: d.doc.name }" :consequence="d.doc.open_version ? __('Mở bản nháp đang có {0} (phiên bản {1}); không tạo thêm bản mới.', [d.doc.open_version.name, d.doc.open_version.version_no]) : d.doc.newer_procedure ? __('Tạo bản Nháp phiên bản {0} theo quy trình {1}. Dòng của bước còn giữ được chép sang; dòng của bước đã bỏ được đánh dấu.', [d.doc.version_no + 1, d.doc.newer_procedure]) : __('Tạo bản Nháp phiên bản {0} từ bộ này; mọi dòng phải xác nhận lại.', [d.doc.version_no + 1])" :busy="busy" :error="confirmError" @close="versioning = false" @ok="newVersion" />
		<NcConfirm v-if="deleting" :title="__('Xóa dòng định mức')" :ok-label="__('Xóa')" :identity="{ name: res(deleting).name, code: deleting.line_id }" :consequence="__('Dòng bị xóa khỏi bộ định mức; mã dòng không dùng lại.')" :busy="busy" @close="deleting = null" @ok="removeLine" />
		<NcConfirm v-if="dup" :title="__('Dòng trùng nguồn lực')" :ok-label="__('Vẫn lưu')" :consequence="__('Bước này đã có dòng cùng nguồn lực: {0}. Vẫn lưu dòng này?', [dup.lines])" :busy="busy" @close="dup = null" @ok="saveLine(dup.values, true)" />
		<NcConfirm v-if="confirm" :title="__('Xác nhận chuyên môn')" :ok-label="__('Xác nhận chuyên môn')" :identity="confirm.identity" :consequence="__('Bộ định mức chuyển cho Tài chính khóa. Khoa không sửa được nữa.')" :warnings="confirm.warnings" :busy="busy" :error="confirmError" @close="confirm = null" @ok="doConfirmSet" />
		<NcConfirm v-if="copying" :title="__('Chép sang hệ thống khác')" :ok-label="__('Chép')" :identity="{ name: d.doc.technical_service_name, code: d.doc.name }" :consequence="__('Tạo bộ định mức Nháp mới cho hệ thống được chọn; mọi dòng phải xác nhận lại.')" :valid="!!copyTo" :busy="busy" :error="confirmError" @close="copying = false" @ok="doCopy">
			<label>{{ __("Hệ thống xét nghiệm") }} *<select v-model="copyTo"><option value="">—</option><option v-for="s in d.meta.other_test_systems" :key="s.name" :value="s.name">{{ system(s) }}</option></select></label>
		</NcConfirm>
		<template v-if="id" #act>
			<p>{{ hint }}</p>
			<div class="bs">
				<a class="b" :href="'#' + screen">{{ __("Đổi bộ định mức") }}</a>
				<button v-if="has('copy_norm_set') && !confirmMode" type="button" class="b" :disabled="busy" @click="((copying = true), (copyTo = ''), (confirmError = ''))">{{ __("Chép sang hệ thống khác") }}</button>
				<button v-if="has('new_version') && !confirmMode" type="button" class="b" :disabled="busy" @click="((versioning = true), (confirmError = ''))">{{ __("Tạo phiên bản mới") }}</button>
				<button v-if="canConfirm" type="button" class="b p" :disabled="busy || d.blockers.length > 0 || d.set_blockers.length > 0 || notReady.length > 0" @click="confirmSet">{{ __("Xác nhận chuyên môn") }}</button>
			</div>
		</template>
	</NcScreen>
</template>

<script>
import { computed, nextTick, reactive, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcConfirm from "../../components/NcConfirm.vue";
import NcName from "../../components/NcName.vue";
import NcPager from "../../components/NcPager.vue";
import NcPicker from "../../components/NcPicker.vue";
import NcActivity from "../../components/NcActivity.vue";
import NormLineDetail from "./NormLineDetail.vue";
import NormMatrix from "./NormMatrix.vue";
import NormTemplateItems from "./NormTemplateItems.vue";
import { packArg, q4 } from "./clinical.js";
import { canOpen, recordOf } from "../../routes.js";
import LinkAi from "./LinkAi.vue";
import ClsNormAi from "./ClsNormAi.vue";
import { download } from "../../upload.js";
import NormLineForm from "../../components/NormLineForm.vue";
import { perCase } from "../../allowance.js";
import { COMPONENT_LABEL } from "../../names.js";
import { lockWarningLines } from "../../warnings.js";
import { call, getList } from "../../api.js";
import { useLoad, toast, toastNext } from "../../load.js";
import { withNames } from "../../names.js";
import { dg, n2, ngayGio, nk, num } from "../../format.js";
import { __ } from "../../i18n.js";

const COLS_KEY = "nc_norm_cols";
const DEFAULT_COLS = { wastage: true, rate: true };
const MISSING_ROLE = "Thiếu dòng Phụ cấp theo ca của vai trò"; // đầu câu của norm.validation.allowance_blockers
const STATES = ["Nháp", "Đã xác nhận chuyên môn", "Đã khóa", "Đã thay thế"];
// bs.dm, tk.dm, xn.dm (SCR-DSK-013, 014): đọc norm_view.get_norm_view; ghi qua norm.save_line, delete_line, save_head,
// confirm_line, confirm_set, create_norm_set, copy_norm_set, new_version. Tiền tạm tính lấy nguyên từ API; client không nhân, không cộng.
export default {
	name: "NormSet",
	components: { NcScreen, NcConfirm, NcName, NcPager, NcPicker, NormLineForm, LinkAi, ClsNormAi, NcActivity, NormLineDetail, NormMatrix, NormTemplateItems },
	props: { arg: { type: String, default: "" }, screen: { type: String, default: "bs.dm" }, readOnly: Boolean, confirmMode: Boolean },
	setup(props) {
		// Địa chỉ: #màn/<bộ định mức> · #màn/+procedure=<quy trình> (điền sẵn khi tạo từ dịch vụ, quy trình).
		const id = props.arg.startsWith("+") ? "" : props.arg;
		const extra = ref({ notes: [], names: {}, qc_plan: null });
		const view = async () => {
			const [v, x] = await Promise.all([call("normcore.api.norm_view.get_norm_view", { norm_set: id }), call("normcore.api.norm_notes.get_notes", { norm_set: id }).catch(() => null)]);
			if (x) extra.value = x;
			return v;
		};
		const { state, data, error, reload, refresh } = useLoad(async () => {
			if (id) return view();
			const filters = props.screen === "xn.dm" ? { test_system: ["is", "set"] } : null;
			const rows = await getList("NC Norm Set", filters, ["name", "technical_service", "department", "status", "version_no", "test_system", "needs_update"], { order_by: "modified desc", limit_page_length: 0 });
			return withNames(rows, ["technical_service", "department"]);
		});
		const busy = ref(false);
		const note = ref("");
		const progress = ref("");
		const picked = ref([]);
		const confirm = ref(null);
		const confirmError = ref("");
		const form = ref(null);
		const formError = ref("");
		const deleting = ref(null);
		const dup = ref(null);
		const copying = ref(false);
		const copyTo = ref("");
		const d = computed(() => (id ? data.value : null));
		const draft = computed(() => !!d.value && d.value.doc.status === "Nháp");
		const has = (a) => !!d.value && !props.readOnly && d.value.actions.includes(a);
		// Bộ đã khóa cũng phải báo thiếu dòng phụ cấp (YC-17); câu chặn cùng ý của máy chủ gộp vào khung này (YC-31).
		const lackRoles = computed(() => !!d.value && !!d.value.allowance && d.value.allowance.missing_roles.length > 0 && ["Nháp", "Đã khóa"].includes(d.value.doc.status));
		const otherBlockers = computed(() => (!d.value ? [] : lackRoles.value ? d.value.set_blockers.filter((b) => !b.startsWith(MISSING_ROLE)) : d.value.set_blockers));
		// Danh sách
		const q = ref("");
		const fState = ref(props.confirmMode ? "Nháp" : "");
		const start = ref(0);
		const fDept = ref("");
		const fSystem = ref("");
		const fUpdate = ref(false);
		// Bộ trống hoặc lập theo quy trình cũ thì chưa đủ điều kiện (N9); máy chủ chặn cùng điều kiện.
		const notReady = computed(() => {
			if (!d.value || d.value.doc.status !== "Nháp") return [];
			const out = [];
			if (!d.value.groups.some((g) => g.lines.some((l) => !l.is_excluded))) out.push(__("Bộ định mức chưa có dòng nguồn lực nào"));
			if (d.value.doc.needs_update) out.push(__("Bộ định mức lập theo quy trình cũ, cần cập nhật theo quy trình mới"));
			return out;
		});
		watch([q, fState, fDept, fSystem, fUpdate], () => (start.value = 0));
		const rows = computed(() => (!id && data.value ? data.value : []));
		const list = computed(() => {
						const t = q.value.trim().toLowerCase();
			return rows.value.filter((r) => (!fState.value || r.status === fState.value) && (!fDept.value || r.department === fDept.value) && (!fSystem.value || r.test_system === fSystem.value) && (!fUpdate.value || r.needs_update) && (!t || [r.name, r.technical_service, r.technical_service_label, r.department, r.department_label].join(" ").toLowerCase().includes(t)));
		});
		// Tạo bộ
		const nw = reactive({ procedure: "", title: "", system: "", opt: null });
		watch(() => nw.procedure, async (v) => {
			nw.opt = null;
			nw.system = note.value = "";
			if (!v) return;
			try {
				nw.opt = await call("normcore.api.norm.create_options", { procedure: v });
			} catch (e) {
				note.value = e.message;
			}
		});
		async function findProcedure(txt) {
			const like = "%" + txt + "%";
			let or = null;
			if (txt) {
				const sv = await getList("NC Technical Service", { service_name: ["like", like] }, ["name"], { limit_page_length: 100 });
				or = [["name", "like", like], ...(sv.length ? [["technical_service", "in", sv.map((x) => x.name)]] : [])];
			}
			const rows = await getList("NC Clinical Procedure", { workflow_state: "Đã ban hành" }, ["name", "technical_service", "department", "version_no"], { or_filters: or, limit_page_length: 20, order_by: "modified desc" });
			return (await withNames(rows, ["technical_service", "department"])).map((r) => ({ name: r.name, title: [r.technical_service_label, r.department_label || r.department, "v" + r.version_no].join(" · ") }));
		}
		if (props.arg.startsWith("+procedure=")) {
			const name = props.arg.slice(11);
			findProcedure(name).catch(() => []).then((found) => ((nw.title = (found.find((x) => x.name === name) || {}).title || ""), (nw.procedure = name)));
		}
		// Dòng của bộ: lọc, thu gọn, chọn cột, nhảy tới dòng.
		const lf = reactive({ q: "", component: "", level: "", attention: false, excluded: true });
		const folded = reactive({});
		const detail = ref("");
		const at = ref("");
		const choosing = ref(false);
		const versioning = ref(false);
		const outcome = ref(null);
		const cols = ref({ ...DEFAULT_COLS });
		try {
			cols.value = { ...DEFAULT_COLS, ...JSON.parse(localStorage.getItem(COLS_KEY) || "{}") };
		} catch (e) {
			/* trình duyệt chặn lưu: dùng cột mặc định */
		}
		const saveCols = (v) => {
			cols.value = v;
			try {
				localStorage.setItem(COLS_KEY, JSON.stringify(v));
			} catch (e) {
				/* chỉ giữ tới khi rời màn */
			}
		};
		const optCols = computed(() => [...(d.value && d.value.meta.is_paraclinical ? [["level", __("Mức tính chi phí")], ["k", __("Nhân hệ số k")]] : []), ["hospital", __("Định mức bệnh viện")], ["authority", __("Định mức cơ quan ban hành")], ["wastage", __("Hao hụt (%)")], ["basis", __("Căn cứ")], ["rate", __("Đơn giá")]]);
		const on = (key) => !!cols.value[key] && optCols.value.some((c) => c[0] === key);
		const allLines = computed(() => ((d.value && d.value.groups) || []).flatMap((g) => g.lines));
		const groups = computed(() => {
			if (!d.value) return [];
			const t = lf.q.trim().toLowerCase();
			const blocked = new Set((d.value.blockers || []).map((b) => b.line_id));
			const keep = (l) =>
				(!lf.component || l.component === lf.component) && (!lf.level || l.cost_level === lf.level) && (lf.excluded || !l.excluded) &&
				(!lf.attention || blocked.has(l.line_id) || l.duplicate_of.length > 0 || l.unlinked || l.placeholder || l.qc_conflict || l.no_price) &&
				(!t || (l.line_id + " " + (l.resource_label || "") + " " + (l.template_item || "")).toLowerCase().includes(t));
			return d.value.groups.map((g) => ({ ...g, key: g.removed ? "removed" : g.step_id || "service", shown: g.lines.filter(keep) }));
		});
		watch(lf, () => (picked.value = [])); // không xác nhận nhầm dòng đang bị ẩn
		async function focusLine(line) {
			Object.assign(lf, { q: "", component: "", level: "", attention: false, excluded: true });
			Object.keys(folded).forEach((k) => (folded[k] = false));
			at.value = detail.value = line;
			await nextTick();
			const el = document.getElementById("nl-" + line);
			if (el) (el.scrollIntoView({ block: "center" }), el.focus({ preventScroll: true }));
		}
		async function run(fn, done, errRef) {
			busy.value = true;
			(errRef || note).value = "";
			try {
				const out = await fn();
				if (done) toast(done);
				return out === undefined ? true : out;
			} catch (e) {
				(errRef || note).value = e.message;
				return false;
			} finally {
				busy.value = false;
			}
		}
		const open = (name, msg) => {
			toastNext(msg);
			location.hash = "#" + props.screen + "/" + encodeURIComponent(name);
		};
		const what = () => d.value.doc.technical_service_name + " · " + d.value.doc.name;
		// Xác nhận lần lượt từng dòng qua API sẵn có; dừng ở dòng lỗi đầu tiên và báo dòng nào (C5).
		async function confirmLines(ids) {
			busy.value = true;
			note.value = "";
			let done = 0;
			try {
				for (const line_id of ids) {
					progress.value = __("Đang xác nhận {0}/{1}", [done + 1, ids.length]);
					await call(perCase(allLines.value.find((l) => l.line_id === line_id)) ? "normcore.api.norm_allowance.confirm_allowance_line" : "normcore.api.norm.confirm_line", { norm_set: id, line_id });
					done++;
				}
				toast(__("Đã xác nhận {0} dòng: {1}", [done, what()]));
			} catch (e) {
				note.value = __("Đã xác nhận {0} dòng, dừng ở dòng {1}: {2}", [done, ids[done], e.message]);
			}
			picked.value = [];
			progress.value = "";
			await refresh();
			busy.value = false;
		}
		async function saveLine(values, allow) {
			const target = form.value;
			const v = { ...values };
			if (!target.line) Object.assign(v, target.group.step_id ? { step_id: target.group.step_id, service_level: 0 } : { service_level: 1 });
			const out = await run(() => call("normcore.api.norm.save_line", { norm_set: id, line_id: target.line ? target.line.line_id : null, values: v, allow_duplicate: allow ? 1 : 0 }), "", formError);
			if (!out) return void (dup.value = null);
			if (out.saved === false) return void (dup.value = { values, lines: out.duplicates.map((x) => x.line_id).join(", ") });
			dup.value = form.value = null;
			toast(__("Đã lưu dòng định mức: {0}", [what()]));
			await refresh();
		}
		const system = (x) => x.name + (x.main_equipment ? " · " + x.main_equipment : "");
		const setHref = (name) => "#" + props.screen + "/" + encodeURIComponent(name);
		const personas = (((window.nc_boot || {}).boot || {}).personas || []).map((p) => p.key);
		return {
			id, extra, fDept, fSystem, fUpdate, lf, folded, detail, at, choosing, versioning, outcome, optCols, on, allLines, groups, focusLine, system, setHref, recordOf, q4, ngayGio,
			depts: computed(() => [...new Map(rows.value.map((r) => [r.department, r.department_label || r.department])).entries()]),
			systems: computed(() => [...new Set(rows.value.map((r) => r.test_system).filter(Boolean))].sort()),
			span: computed(() => 6 + optCols.value.filter((c) => on(c[0])).length),
			shownCount: computed(() => groups.value.reduce((n, g) => n + g.shown.length, 0)),
			removedCount: computed(() => allLines.value.filter((l) => l.step_removed).length),
			needTube: computed(() => !!d.value && d.value.doc.status === "Nháp" && !!d.value.doc.test_system && !(Number(d.value.doc.tests_per_tube) > 0) && allLines.value.some((l) => l.cost_level === "TUBE" && !l.excluded)),
			returned: computed(() => (draft.value && extra.value.notes.find((n) => n.text.startsWith("Trả lại về Nháp"))) || null),
			timeHref: computed(() => (d.value ? "#" + (props.screen === "xn.dm" ? "dd.kq" : "bs.kq") + "/" + packArg({ technical_service: d.value.doc.technical_service, department: d.value.doc.department, procedure: d.value.doc.procedure, norm_set: id }) : "")),
			compareHref: computed(() => (canOpen("tk.ss") && d.value.doc.newer_procedure ? "#tk.ss/" + encodeURIComponent(d.value.doc.procedure) + "/" + encodeURIComponent(d.value.doc.newer_procedure) : "")),
			formProps: computed(() => ({ normSet: id, options: d.value.options, cap: Number(d.value.wastage_cap) || 0, paraclinical: !!d.value.meta.is_paraclinical, hasSystem: !!d.value.doc.test_system, templateItems: d.value.doc.norm_template ? d.value.template_items : [] })),
			lineIn: (text) => (String(text).match(/\bL\d{2,}\b/) || []).find((x) => allLines.value.some((l) => l.line_id === x)) || "",
			levelOf: (l) => (d.value.options.cost_level.find((o) => o.value === l.cost_level) || {}).label || l.cost_level || "—",
			setCol: (key, v) => saveCols({ ...cols.value, [key]: v }),
			presetCols: (all) => saveCols(all ? Object.fromEntries(optCols.value.map((c) => [c[0], true])) : { ...DEFAULT_COLS, level: false, k: false, hospital: false, authority: false, basis: false }),
			toggleAll: () => {
				const fold = groups.value.some((g) => !folded[g.key]);
				groups.value.forEach((g) => (folded[g.key] = fold));
			},
			addTo: async (step) => {
				const g = groups.value.find((x) => x.step_id === step);
				if (!g) return;
				folded[g.key] = false;
				formError.value = "";
				form.value = { group: g, line: null };
				await nextTick();
				const el = document.querySelector("#nc-app .nc-step-form");
				if (el) el.scrollIntoView({ block: "center" });
			},
			// Dòng của bước đã bỏ: gán bước khác hoặc chuyển thành chung cho cả dịch vụ (FR-NORM-015).
			reassign: async (l, to) => {
				if (!to) return;
				const values = to === "*" ? { service_level: 1, step_id: null } : { step_id: to, service_level: 0 };
				await run(() => call("normcore.api.norm.save_line", { norm_set: id, values, line_id: l.line_id, allow_duplicate: 1 }), __("Đã chuyển dòng {0}", [l.line_id]));
				await refresh();
			},
			perCase, draft, lackRoles, otherBlockers,
			addCase: async () => {
				await run(() => call("normcore.api.norm_allowance.add_allowance_lines", { norm_set: id }), __("Đã thêm dòng Phụ cấp theo ca"));
				await refresh();
			},
			refresh, file: (method, args) => run(() => download(method, args)),
			state, error, reload, d, busy, note, progress, picked, confirm, confirmError, form, formError, deleting, dup, copying, copyTo, has, q, fState, start, list, nw, findProcedure, STATES,
			LABEL: COMPONENT_LABEL,
			notReady,
			page: computed(() => list.value.slice(start.value, start.value + 50)),
			canEdit: computed(() => has("save_line") && !props.confirmMode),
			canConfirm: computed(() => draft.value && has("confirm_line") && props.confirmMode),
			title: computed(() => (d.value ? __("Bộ định mức kinh tế kỹ thuật · {0}", [d.value.doc.technical_service_name]) : props.confirmMode ? __("Xác nhận định mức kinh tế kỹ thuật") : __("Định mức kinh tế kỹ thuật"))),
			sub: computed(() => (d.value ? [d.value.doc.name, d.value.doc.department_name].filter(Boolean).join(" · ") : props.confirmMode ? __("Xác nhận từng dòng rồi xác nhận chuyên môn cả bộ.") : __("Sửa định mức từng dòng ở bộ Nháp."))),
			hint: computed(() => {
				if (!d.value) return "";
				const st = d.value.doc.status;
				if (st === "Đã xác nhận chuyên môn") return __("Đã xác nhận chuyên môn — chờ Tài chính khóa.");
				if (st !== "Nháp") return __("Bộ định mức {0}.", [st.toLowerCase()]);
				if (notReady.value.length) return __("Chưa đủ điều kiện xác nhận: {0}.", [notReady.value.join("; ")]);
				if (d.value.unconfirmed_count) return __("Còn {0} dòng chưa xác nhận.", [d.value.unconfirmed_count]);
				return d.value.blockers.length || d.value.set_blockers.length || notReady.value.length ? __("Còn điều kiện chưa đủ, xem cảnh báo phía trên.") : __("Bộ định mức đủ điều kiện xác nhận chuyên môn.");
			}),
			res: (l) => ({ name: String(l.resource_label || "").replace(l.resource + " — ", "") || __("Chưa liên kết danh mục"), code: l.resource || "" }),
			// Đơn giá kèm đơn vị (C4): "63.381 đ/giờ", "950.000 đ ÷ 400 lần dùng"
			rate: (l) => (l.cost.rate == null ? "—" : l.divided_by ? __("{0} ÷ {1} lần dùng", [dg(l.cost.rate), l.divided_by]) : l.unit ? dg(l.cost.rate) + "/" + l.unit : dg(l.cost.rate)),
			blockerOf: (l) => {
				const b = (d.value.blockers || []).find((x) => x.line_id === l.line_id);
				return b ? b.reasons.join(", ") : __("Chưa xác nhận");
			},
			show: (v) => (v ? n2(v) : ""),
			openForm: (group, line) => ((formError.value = ""), (form.value = { group, line })),
			saveLine, confirmLines,
			saveHead: async (v) => (await run(() => call("normcore.api.norm.save_head", { norm_set: id, values: { tests_per_tube: num(v) || 0 } }), __("Đã lưu số xét nghiệm trên một ống mẫu"))) && refresh(),
			removeLine: async () => {
				const l = deleting.value;
				await run(() => call("normcore.api.norm.delete_line", { norm_set: id, line_id: l.line_id }), __("Đã xóa dòng {0}: {1}", [l.line_id, what()]));
				deleting.value = null;
				await refresh();
			},
			confirmSet: async () => {
				confirmError.value = "";
				const w = await run(() => call("normcore.api.norm_warnings.get_lock_warnings", { norm_set: id }));
				const doc = d.value.doc;
				if (w) confirm.value = { warnings: lockWarningLines(w), identity: { name: doc.technical_service_name, code: doc.name, sub: [doc.department_name || doc.department, "v" + doc.version_no].join(" · ") } };
			},
			doConfirmSet: async () => {
				const ok = await run(() => call("normcore.api.norm.confirm_set", { norm_set: id }), __("Đã xác nhận chuyên môn: {0}", [what()]));
				confirm.value = null;
				if (!ok) return window.scrollTo(0, 0); // lỗi từng dòng hiện ở đầu màn, bấm được tới dòng
				await refresh();
			},
			create: async () => {
				const r = await run(() => call("normcore.api.norm.create_norm_set", { procedure: nw.procedure, test_system: nw.system || null }));
				if (r) open(r.name, r.message || __("Đã tạo bộ định mức {0}", [r.name]));
			},
			newVersion: async () => {
				const r = await run(() => call("normcore.api.norm.new_version", { norm_set: id }), "", confirmError);
				if (!r) return;
				versioning.value = false;
				if (r.existing || r.message) return open(r.name, r.message);
				if (!r.procedure) return open(r.name, __("Đã tạo phiên bản mới {0}", [r.name]));
				outcome.value = {
					name: r.name,
					title: __("Đã tạo phiên bản mới {0}", [r.name]),
					lines: [
						__("Chép sang {0} dòng: {1}", [r.carried.length, r.carried.join(", ") || "—"]),
						__("{0} dòng thuộc bước đã bỏ: {1}", [r.removed.length, r.removed_steps.join(", ") || "—"]),
						__("Bước chưa có dòng nào: {0}", [r.steps_without_lines.join(", ") || "—"]),
					],
				};
				window.scrollTo(0, 0);
			},
			doCopy: async () => {
				const r = await run(() => call("normcore.api.norm.copy_norm_set", { source: id, test_system: copyTo.value }), "", confirmError);
				if (!r) return;
				copying.value = false;
				if (r.message) return open(r.name, r.message);
				if (!(r.skipped || []).length) return open(r.name, __("Đã chép sang {0}", [r.name]));
				outcome.value = { name: r.name, title: __("Đã chép sang {0}. Các dòng sau không chép được:", [r.name]), lines: r.skipped.map((x) => x.line_id + " — " + x.reason) };
				window.scrollTo(0, 0);
			},
			dg, n2, nk, __,
		};
	},
};
</script>
