<template>
	<div class="nc-ng">
		<div v-if="!name && !loading" class="text-muted" role="note">
			{{ __("Pick a norm set from the list.") }}
			<a href="/app/nc-norm-set">{{ __("Norm sets") }}</a>
		</div>
		<div v-if="loading" class="text-muted" role="status">{{ __("Loading...") }}</div>
		<div v-if="error" class="nc-ng__error" role="alert">
			{{ error }}
			<button v-if="name" type="button" class="btn btn-default btn-xs" @click="load(name)">{{ __("Retry") }}</button>
		</div>

		<template v-if="data">
			<header class="nc-ng__head">
				<div class="nc-ng__title">
					<span ref="state" tabindex="-1" class="indicator-pill" :class="stateColor(data.doc.status)">{{ __(data.doc.status) }}</span>
					<span v-if="data.doc.needs_update" class="indicator-pill yellow">{{ __("Needs update") }}</span>
					<span>{{ __("Version") }} {{ data.doc.version_no }}</span>
					<span class="text-muted">{{ data.doc.department }}</span>
					<a v-if="data.doc.test_system" :href="'/app/nc-test-system/' + encodeURIComponent(data.doc.test_system)">{{ __("System") }} {{ data.doc.test_system_label }}</a>
					<span v-else-if="isCls" class="indicator-pill orange">{{ __("No test system linked") }}</span>
					<a :href="'/app/nc-clinical-procedure/' + encodeURIComponent(data.doc.procedure)" :title="data.doc.procedure">{{ __("Source procedure") }}</a>
					<a v-if="data.doc.newer_procedure" :href="'/app/nc-clinical-procedure/' + encodeURIComponent(data.doc.newer_procedure)">{{ __("New procedure: {0}", [data.doc.newer_procedure]) }}</a>
					<span v-if="data.doc.needs_update && data.doc.step_change_note" class="text-muted">{{ data.doc.step_change_note }}</span>
				</div>
				<div class="nc-ng__actions" role="toolbar" :aria-label="__('Norm set actions')">
					<button v-if="can('confirm_set')" type="button" class="btn btn-primary btn-sm" :disabled="busy" @click="startAction('confirm_set')">{{ __("Confirm professionally") }}</button>
					<button v-if="can('lock_set')" type="button" class="btn btn-primary btn-sm" :disabled="busy" @click="startAction('lock_set')">{{ __("Lock") }}</button>
					<button v-if="can('save_line')" type="button" class="btn btn-default btn-sm" :disabled="busy" @click="openAdd">{{ __("Add line") }}</button>
					<details ref="menu" class="nc-ng__menu">
						<summary class="btn btn-default btn-sm">{{ __("More actions") }}</summary>
						<div class="nc-ng__menu-list" @click="closeMenus">
							<button v-if="can('new_version')" type="button" class="nc-ng__menu-item" :disabled="busy" @click="startAction('new_version')">{{ data.doc.newer_procedure ? __("Create version from new procedure") : __("Create new version") }}</button>
							<button v-if="can('return_set')" type="button" class="nc-ng__menu-item" :disabled="busy" @click="startAction('return_set')">{{ __("Return to draft") }}</button>
							<button v-if="can('copy_norm_set')" type="button" class="nc-ng__menu-item" :disabled="busy" @click="openCopy">{{ __("Copy to another system") }}</button>
							<button type="button" class="nc-ng__menu-item" :disabled="busy" @click="exportExcel">{{ __("Export Excel") }}</button>
							<a v-if="data.doc.previous_version" class="nc-ng__menu-item" href="#" @click.prevent="open(data.doc.previous_version)">{{ __("Previous version") }}: {{ data.doc.previous_version }}</a>
							<a v-if="data.doc.copied_from" class="nc-ng__menu-item" href="#" @click.prevent="open(data.doc.copied_from)">{{ __("Copied from") }} {{ data.doc.copied_from }}</a>
							<a v-if="data.doc.norm_template" class="nc-ng__menu-item" :href="'/app/nc-norm-template/' + encodeURIComponent(data.doc.norm_template)">{{ __("Template") }}: {{ data.doc.norm_template }}</a>
						</div>
					</details>
				</div>
			</header>

			<div v-if="data.doc.status === 'Đã xác nhận chuyên môn'" class="nc-ng__notice" role="note">{{ __("Confirmed professionally, waiting for Finance to lock. It cannot be edited.") }}</div>
			<div v-else-if="closed" class="nc-ng__notice" role="note">{{ __("This record is {0} and cannot be edited. Create a new version.", [__(data.doc.status)]) }}</div>
			<div v-else-if="!canEdit" class="nc-ng__notice" role="note">{{ __("You can only view this norm set.") }}</div>
			<section v-if="changeStrip" class="nc-ng__warn" role="status" :aria-label="__('Changes from new procedure')">
				<strong>{{ __("Changes from new procedure") }}</strong>
				<div v-if="removedCount">
					{{ __("Removed step: {0} lines", [removedCount]) }} <span class="indicator-pill red">{{ __("Removed step") }}</span>
					<button type="button" class="btn btn-default btn-xs" @click="focusRemoved">{{ __("View these lines") }}</button>
					<div class="text-muted nc-ng__small">{{ __("Assign another step, move to whole service, or delete before professional confirmation.") }}</div>
				</div>
				<div v-if="data.steps_without_lines.length">
					{{ __("Steps without lines") }}:
					<template v-for="m in data.steps_without_lines" :key="m.step_id">
						<button v-if="canEdit" type="button" class="indicator-pill orange nc-ng__link" :aria-label="__('Add line for step {0}', [m.step_id])" @click="openAddFor(m.step_id)">{{ m.step_id }} · {{ m.step_title }}</button>
						<span v-else class="indicator-pill orange">{{ m.step_id }} · {{ m.step_title }}</span>
					</template>
				</div>
			</section>
			<div v-if="blockers.length && data.doc.status === 'Nháp'" class="nc-ng__warn" role="note">
				{{ __("{0} lines are not ready for professional confirmation", [blockers.length]) }}
				<button type="button" class="btn btn-default btn-xs" @click="onlyAttention = !onlyAttention">{{ onlyAttention ? __("Show all lines") : __("Filter these lines") }}</button>
			</div>
			<div v-for="w in data.warnings" :key="w.code" class="nc-ng__warn" role="note">
				{{ w.message }}
				<a v-if="data.doc.test_system" :href="'/app/nc-qc-plan?test_system=' + encodeURIComponent(data.doc.test_system)">{{ __("Open quality plan") }}</a>
			</div>
			<div v-if="setBlockers.length && data.doc.status === 'Nháp'" class="nc-ng__warn" role="note">
				<div>{{ __("Cannot confirm professionally yet:") }}</div>
				<ul class="nc-ng__list">
					<li v-for="(b, i) in setBlockers" :key="i">{{ b }}</li>
				</ul>
				<button v-if="hasPlaceholder" type="button" class="btn btn-default btn-xs" @click="onlyAttention = !onlyAttention">{{ onlyAttention ? __("Show all lines") : __("Filter placeholder lines") }}</button>
			</div>
			<div v-if="isCls && data.doc.test_system" class="nc-ng__form nc-ng__tpt">
				<label for="nc-ng-tpt">{{ __("Average tests per sample tube") }}</label>
				<input v-if="can('save_head')" id="nc-ng-tpt" ref="tpt" :value="data.doc.tests_per_tube || ''" type="number" step="any" min="0" class="form-control nc-ng__cell num" :class="{ 'nc-ng__need': needTpt }" :aria-invalid="needTpt ? 'true' : 'false'" @change="saveTpt($event.target.value)" />
				<span v-else>{{ data.doc.tests_per_tube ? num(data.doc.tests_per_tube) : "" }}</span>
				<span v-if="needTpt" class="text-muted nc-ng__small">{{ __("Required before professional confirmation (a line is per tube)") }}</span>
			</div>
			<div v-if="!data.summary.parameter_set" class="text-muted nc-ng__small">
				{{ __("Wastage cap {0}% (Assumption, to be confirmed: no effective parameter set)", [data.wastage_cap]) }}
			</div>

			<div v-if="actionError" class="nc-ng__error" role="alert">
				<div v-for="(l, i) in actionError.lines" :key="i">
					<button v-if="l.line_id" type="button" class="nc-ng__link" @click="focusLine(l.line_id)">{{ l.text }}</button>
					<button v-else-if="l.tpt" type="button" class="nc-ng__link" @click="focusTpt">{{ l.text }}</button>
					<span v-else>{{ l.text }}</span>
				</div>
			</div>

			<form v-if="pending && pending.needsReason" class="nc-ng__form" @submit.prevent="runAction" @keydown.esc="pending = null">
				<label for="nc-ng-reason">{{ __("Return reason") }}</label>
				<textarea id="nc-ng-reason" v-model="reason" class="form-control" rows="2" required></textarea>
				<button type="submit" class="btn btn-primary btn-sm" :disabled="busy || !reason.trim()">{{ __("Return to draft") }}</button>
				<button type="button" class="btn btn-default btn-sm" @click="pending = null">{{ __("Cancel") }}</button>
			</form>
			<div v-else-if="pending" class="nc-ng__form" role="alertdialog" :aria-label="pending.message">
				<span>{{ pending.message }}</span>
				<button type="button" class="btn btn-primary btn-sm" :disabled="busy" @click="runAction">{{ __("Confirm") }}</button>
				<button type="button" class="btn btn-default btn-sm" @click="pending = null">{{ __("Cancel") }}</button>
			</div>

			<form v-if="copy" class="nc-ng__form" @submit.prevent="runCopy" @keydown.esc="copy = null">
				<label>{{ __("Target system") }}
					<select v-model="copy.target" class="form-control" required>
						<option value="">{{ __("Choose a system") }}</option>
						<option v-for="t in data.meta.other_test_systems" :key="t.name" :value="t.name">{{ t.name }} · {{ t.main_equipment }}</option>
					</select>
				</label>
				<span class="text-muted nc-ng__small">{{ __("Creates a new draft for the target system with the lines whose step still exists; confirmations must be redone.") }}</span>
				<button type="submit" class="btn btn-primary btn-sm" :disabled="busy">{{ __("Copy") }}</button>
				<button type="button" class="btn btn-default btn-sm" @click="copy = null">{{ __("Cancel") }}</button>
				<div v-if="copy.error" class="nc-ng__error" role="alert">{{ copy.error }}</div>
			</form>
			<div v-if="copyResult" class="nc-ng__warn" role="note">
				<div>{{ __("Lines not copied") }}</div>
				<ul class="nc-ng__list"><li v-for="s in copyResult.skipped" :key="s.line_id">{{ s.line_id }} — {{ s.reason }}</li></ul>
				<button type="button" class="btn btn-primary btn-xs" @click="open(copyResult.name)">{{ __("Open new norm set") }}</button>
			</div>

			<form v-if="add" class="nc-ng__form nc-ng__add" @submit.prevent="submitAdd" @keydown.esc="add = null">
				<label>{{ __("Component") }}
					<select v-model="add.component" class="form-control" @change="add.resourceText = ''">
						<option v-for="c in data.options.component" :key="c" :value="c">{{ compLabel(c) }}</option>
					</select>
				</label>
				<label>{{ __("Resource") }}
					<input v-model="add.resourceText" class="form-control" :list="'nc-ng-dl-' + add.component" :aria-label="__('Resource')" @focus="loadOptions(add.component, '')" @input="loadOptions(add.component, add.resourceText)" />
				</label>
				<label>{{ __("Attach to") }}
					<select v-model="add.target" class="form-control" required>
						<option value="">{{ __("Choose a step") }}</option>
						<option v-for="s in data.steps" :key="s.step_id" :value="s.step_id">{{ s.step_id }} · {{ s.step_title }}</option>
						<option value="__service__">{{ __("Whole service") }}</option>
					</select>
				</label>
				<label v-if="add.component === 'LABOR'">{{ __("Headcount") }}<input v-model.number="add.headcount" type="number" min="1" class="form-control" /></label>
				<label>{{ __("Hospital norm") }}<input v-model.number="add.hospital_qty" type="number" step="any" min="0" class="form-control" required /></label>
				<label>{{ __("Unit") }}<input v-model="add.uom" class="form-control" required /></label>
				<label>{{ __("Basis") }}
					<select v-model="add.basis" class="form-control"><option v-for="b in data.options.basis" :key="b" :value="b">{{ __(b) }}</option></select>
				</label>
				<label v-if="isCls">{{ __("Cost level") }}
					<select v-model="add.cost_level" class="form-control"><option v-for="o in data.options.cost_level" :key="o.value" :value="o.value">{{ o.label }}</option></select>
				</label>
				<label v-if="isCls && kAllowedFor(add.component, add.cost_level)"><input v-model="add.apply_k" type="checkbox" /> {{ __("Apply k factor") }}</label>
				<label v-if="isCls && ['DAY', 'PERIOD'].includes(add.cost_level)">{{ __("Attach to") }}
					<select v-model="add.attach_to" class="form-control">
						<option value=""></option>
						<option v-for="a in attachOptions" :key="a" :value="a">{{ a }}</option>
					</select>
				</label>
				<label v-if="isCls && add.attach_to === 'Thiết bị'">{{ __("Attached equipment") }}
					<input v-model="add.attach_equipment" class="form-control" :aria-label="__('Attached equipment')" />
				</label>
				<button type="submit" class="btn btn-primary btn-sm" :disabled="busy">{{ __("Add") }}</button>
				<button type="button" class="btn btn-default btn-sm" @click="add = null">{{ __("Cancel") }}</button>
				<div v-if="add.error" class="nc-ng__error" role="alert">{{ add.error }}</div>
			</form>

			<div class="nc-ng__filters">
				<label class="sr-only" for="nc-ng-q">{{ __("Search") }}</label>
				<input id="nc-ng-q" v-model="q" class="form-control nc-ng__q" :placeholder="__('Search line or resource')" />
				<label class="sr-only" for="nc-ng-comp">{{ __("Component") }}</label>
				<select id="nc-ng-comp" v-model="compFilter" class="form-control nc-ng__comp">
					<option value="">{{ __("All components") }}</option>
					<option v-for="c in data.options.component" :key="c" :value="c">{{ compLabel(c) }}</option>
				</select>
				<template v-if="isCls">
					<label class="sr-only" for="nc-ng-level">{{ __("Cost level") }}</label>
					<select id="nc-ng-level" v-model="levelFilter" class="form-control nc-ng__comp">
						<option value="">{{ __("All cost levels") }}</option>
						<option v-for="o in data.options.cost_level" :key="o.value" :value="o.value">{{ o.label }}</option>
					</select>
				</template>
				<label><input v-model="onlyAttention" type="checkbox" /> {{ __("Only lines needing attention") }}</label>
				<label><input v-model="showExcluded" type="checkbox" /> {{ __("Show excluded lines") }}</label>
				<button type="button" class="btn btn-default btn-xs" @click="toggleAll">{{ __("Collapse or expand all steps") }}</button>
				<details class="nc-ng__menu nc-ng__colmenu">
					<summary class="btn btn-default btn-xs">{{ __("Columns") }} ({{ shownOptional }}/{{ optionalCols.length }})</summary>
					<div class="nc-ng__menu-list">
						<div class="nc-ng__presets">
							<button type="button" class="btn btn-default btn-xs" @click="setCols('essential')">{{ __("Essential columns") }}</button>
							<button type="button" class="btn btn-default btn-xs" @click="setCols('all')">{{ __("All columns") }}</button>
						</div>
						<label v-for="c in optionalCols" :key="c.key" class="nc-ng__menu-item"><input type="checkbox" :checked="col[c.key]" @change="toggleCol(c.key, $event.target.checked)" /> {{ c.label }}<span v-if="c.hint" class="text-muted nc-ng__small nc-ng__hint">{{ c.hint }}</span></label>
					</div>
				</details>
				</div>

			<datalist v-for="c in data.options.component" :id="'nc-ng-dl-' + c" :key="c">
				<option v-for="o in resourceOptions[c] || []" :key="o.value" :value="o.label"></option>
			</datalist>

			<div v-if="!totalLines" class="text-muted" role="note">{{ __("This norm set has no lines yet.") }}</div>
			<div class="nc-ng__scroll">
				<table v-if="totalLines" class="nc-ng__table" role="grid" :aria-label="__('Norm grid')">
					<thead>
						<tr>
							<th scope="col" class="nc-ng__first">{{ __("Resource") }}</th>
							<th v-if="col.line" scope="col">{{ __("Line") }}</th>
							<th v-if="col.component" scope="col">{{ __("Component") }}</th>
							<template v-if="col.level"><th v-if="isCls" scope="col">{{ __("Cost level") }}</th></template>
							<template v-if="col.k"><th v-if="isCls" scope="col">{{ __("Apply k") }}</th></template>
							<th v-if="col.headcount" scope="col" class="num">{{ __("Headcount") }}</th>
							<th scope="col" class="num">{{ __("Hospital norm") }}</th>
							<th v-if="col.authority" scope="col" class="num">{{ __("Authority norm") }}</th>
							<th v-if="col.applied" scope="col" class="num">{{ __("Applied qty") }}</th>
							<th scope="col">{{ __("Unit") }}</th>
							<th v-if="col.wastage" scope="col" class="num">{{ __("Wastage %") }}</th>
							<th v-if="col.basis" scope="col">{{ __("Basis") }}</th>
							<th v-if="col.excluded" scope="col">{{ __("Excluded") }}</th>
							<th scope="col" class="num">{{ __("Provisional amount") }}</th>
							<th scope="col">{{ __("Confirmation") }}</th>
							<th scope="col"><span class="sr-only">{{ __("Line details") }}</span></th>
						</tr>
					</thead>
					<tbody v-for="g in groups" :key="g.key">
						<tr class="nc-ng__group">
							<td :colspan="leadCols">
								<button type="button" class="nc-ng__link" :aria-expanded="!collapsed[g.key]" @click="collapsed[g.key] = !collapsed[g.key]">
									<strong>{{ g.step_id || "" }}</strong> {{ g.title }} <span v-if="g.removed" class="indicator-pill red">{{ __("Removed step") }}</span> <span v-if="g.phase" class="text-muted">· {{ __(g.phase) }}</span>
									<span class="text-muted">({{ g.lines.length }})</span>
								</button>
							</td>
							<td class="num"><span v-if="g.total !== null">{{ vnd(g.total) }}</span></td>
							<td colspan="2"></td>
						</tr>
						<template v-if="!collapsed[g.key]">
							<template v-for="l in g.lines" :key="l.line_id">
								<tr :id="'nc-ng-' + l.line_id" class="nc-ng__row" :class="{ 'nc-ng__row--off': l.excluded, 'nc-ng__row--ai': l.ai_suggested, 'nc-ng__row--hold': l.placeholder }">
									<th scope="row" class="nc-ng__first">
										<input v-if="canEdit" :key="l.line_id + (l.resource || '') + l.component" :value="l.resource_label" class="form-control nc-ng__cell nc-ng__res-input" :list="'nc-ng-dl-' + l.component" :aria-label="__('Resource')" @focus="loadOptions(l.component, '')" @input="loadOptions(l.component, $event.target.value)" @change="commitResource(l, $event.target.value)" />
										<template v-else><span class="nc-ng__res">{{ resName(l) }}</span> <span v-if="resCode(l)" class="text-muted nc-ng__small">{{ resCode(l) }}</span></template>
										<span v-if="l.placeholder" class="indicator-pill orange">{{ __("Required item, no quantity yet") }}: {{ l.template_item }}</span>
										<span v-else-if="l.template_item" class="text-muted nc-ng__small">{{ __("Template") }}: {{ l.template_item }}</span>
										<span v-if="l.unlinked" class="indicator-pill orange">{{ __("Not linked") }}</span>
										<span v-if="l.ai_suggested" class="indicator-pill purple">{{ __("Suggested") }}</span>
										<span v-if="l.step_removed" class="indicator-pill red">{{ __("Removed step: {0}", [l.step_id]) }}</span>
										<span v-if="l.duplicate_of.length" class="indicator-pill orange" :title="__('Duplicate of {0}', [l.duplicate_of.join(', ')])">{{ __("Duplicate") }}</span>
										<span v-if="l.qc_conflict" class="indicator-pill red" role="img" :aria-label="__('Item is already in the quality plan')" :title="__('Item is already in the quality plan of the system; mark it excluded or change the resource')">{{ __("In quality plan") }}</span>
										<span v-if="!col.excluded && l.is_excluded" class="indicator-pill gray" :title="l.exclude_reason || ''">{{ __("Excluded") }}</span>
										<span v-if="!col.headcount && l.component === 'LABOR' && l.headcount > 1" class="text-muted nc-ng__small">{{ __("{0} people", [l.headcount]) }}</span>
									</th>
									<td v-if="col.line">
										<button type="button" class="nc-ng__link" :aria-label="__('Line details') + ' ' + l.line_id" @click="detail = detail === l.line_id ? '' : l.line_id">{{ l.line_id }}</button>
										<span v-if="l.procedure_resource_row" class="text-muted nc-ng__small" :title="__('Source resource row') + ' ' + l.procedure_resource_row">·{{ l.procedure_resource_row }}</span>
									</td>
									<td v-if="col.component">
										<select v-if="canEdit" :value="l.component" class="form-control nc-ng__cell" :aria-label="__('Component')" @change="commit(l, 'component', $event.target.value)">
											<option v-for="c in data.options.component" :key="c" :value="c">{{ compLabel(c) }}</option>
										</select>
										<span v-else>{{ compLabel(l.component) }}</span>
									</td>
									<td v-if="isCls && col.level">
										<select v-if="canEdit" :value="l.cost_level" class="form-control nc-ng__cell" :aria-label="__('Cost level')" @change="commitLevel(l, $event.target.value)">
											<option v-for="o in data.options.cost_level" :key="o.value" :value="o.value">{{ o.label }}</option>
										</select>
										<span v-else>{{ levelLabel(l.cost_level) }}</span>
									</td>
									<td v-if="isCls && col.k">
										<input type="checkbox" :checked="!!l.apply_k" :aria-label="__('Apply k')" :aria-disabled="!canEdit || !kAllowed(l) ? 'true' : 'false'" :title="kAllowed(l) ? '' : __('Only lines per result of drug, chemical or supply type')" @change="toggleK(l, $event)" />
									</td>
									<td v-if="col.headcount" class="num">
										<input v-if="canEdit && l.component === 'LABOR'" :value="l.headcount" type="number" min="1" class="form-control nc-ng__cell num" :aria-label="__('Headcount')" @change="commit(l, 'headcount', Number($event.target.value))" />
										<span v-else-if="l.component === 'LABOR'">{{ l.headcount }}</span>
									</td>
									<td class="num">
										<input v-if="canEdit" :value="l.hospital_qty" type="number" step="any" class="form-control nc-ng__cell num" :aria-label="__('Hospital norm')" @change="commit(l, 'hospital_qty', Number($event.target.value))" />
										<span v-else>{{ num(l.hospital_qty) }}</span>
										<span v-if="levelSuffix(l)" class="text-muted nc-ng__small">{{ levelSuffix(l) }}</span>
										<div v-if="!col.applied && l.authority_qty && l.applied_qty !== l.hospital_qty" class="text-muted nc-ng__small">{{ __("Applied: {0}", [num(l.applied_qty)]) }}</div>
									</td>
									<td v-if="col.authority" class="num">
										<input v-if="canEdit" :value="l.authority_qty || ''" type="number" step="any" class="form-control nc-ng__cell num" :aria-label="__('Authority norm')" @change="commit(l, 'authority_qty', Number($event.target.value))" />
										<span v-else>{{ l.authority_qty ? num(l.authority_qty) : "" }}</span>
									</td>
									<td v-if="col.applied" class="num" :class="{ 'nc-ng__strong': l.authority_qty && l.applied_qty !== l.hospital_qty }">{{ num(l.applied_qty) }}</td>
									<td>
										<input v-if="canEdit" :value="l.uom" class="form-control nc-ng__cell" :aria-label="__('Unit')" @change="commit(l, 'uom', $event.target.value)" />
										<span v-else>{{ l.uom }}</span>
									</td>
									<td v-if="col.wastage" class="num">
										<template v-if="isMaterial(l)">
											<input v-if="canEdit" :value="l.wastage_rate || ''" :disabled="!!l.apply_k" :title="l.apply_k ? __('Wastage is already in the k factor') : ''" type="number" step="any" min="0" class="form-control nc-ng__cell num" :aria-label="__('Wastage %')" @change="commit(l, 'wastage_rate', Number($event.target.value))" />
											<span v-else>{{ l.wastage_rate }}</span>
											<span v-if="l.wastage_rate > data.wastage_cap" class="indicator-pill yellow">{{ __("Over cap") }}</span>
										</template>
									</td>
									<td v-if="col.basis">
										<select v-if="canEdit" :value="l.basis" class="form-control nc-ng__cell" :aria-label="__('Basis')" @change="commit(l, 'basis', $event.target.value)">
											<option v-for="b in data.options.basis" :key="b" :value="b">{{ __(b) }}</option>
										</select>
										<span v-else>{{ __(l.basis) }}</span>
									</td>
									<td v-if="col.excluded">
										<input v-if="canEdit" type="checkbox" :checked="!!l.is_excluded" :aria-label="__('Excluded')" @change="toggleExcluded(l, $event.target.checked)" />
										<span v-else-if="l.is_excluded">{{ __("Yes") }}</span>
										<span v-if="l.is_excluded" class="text-muted">{{ l.exclude_reason }}</span>
									</td>
									<td class="num">
										<span v-if="l.cost.missing" class="text-muted">{{ l.cost.missing }}</span>
										<span v-else>{{ vnd(l.cost.amount, 2) }}</span>
									</td>
									<td>
										<span v-if="l.confirmed_by" :title="l.confirmed_by + ' ' + (l.confirmed_on || '')">✓ {{ l.confirmed_by.split("@")[0] }}</span>
										<span v-else-if="l.step_removed" class="text-muted">{{ __("Needs a step") }}</span>
										<button v-else-if="can('confirm_line')" type="button" class="btn btn-default btn-xs" :disabled="busy" @click="confirmLine(l)">{{ __("Confirm") }}</button>
									</td>
									<td>
										<button type="button" class="btn btn-default btn-xs nc-ng__more" :aria-expanded="detail === l.line_id" :aria-label="__('Line details') + ' ' + l.line_id" @click="detail = detail === l.line_id ? '' : l.line_id">&hellip;</button>
									</td>
								</tr>
								<tr v-if="rowError[l.line_id]" class="nc-ng__rowerr"><td :colspan="leadCols + 3" role="alert" class="nc-ng__error">{{ rowError[l.line_id] }}</td></tr>
								<tr v-if="detail === l.line_id" class="nc-ng__detail">
									<td :colspan="leadCols + 3">
										<div class="text-muted nc-ng__small">{{ __("Line") }} {{ l.line_id }}<span v-if="l.procedure_resource_row"> · {{ __("Source resource row") }} {{ l.procedure_resource_row }}</span></div>
										<label>{{ __("Authority document") }}<input :value="l.authority_ref || ''" :disabled="!canEdit" class="form-control" @change="commit(l, 'authority_ref', $event.target.value)" /></label>
										<label>{{ __("Wastage reason") }}<textarea :value="l.wastage_reason || ''" :disabled="!canEdit" class="form-control" rows="2" @change="commit(l, 'wastage_reason', $event.target.value)"></textarea></label>
										<label>{{ __("Basis reference") }}<input :value="l.basis_ref || ''" :disabled="!canEdit" class="form-control" @change="commit(l, 'basis_ref', $event.target.value)" /></label>
										<label v-if="isCls && ['DAY', 'PERIOD'].includes(l.cost_level)">{{ __("Attach to") }}
											<select :id="'nc-ng-attach-' + l.line_id" :value="l.attach_to || ''" :disabled="!canEdit" class="form-control" @change="commit(l, 'attach_to', $event.target.value)">
												<option value=""></option>
												<option v-for="a in attachOptions" :key="a" :value="a">{{ a }}</option>
											</select>
										</label>
										<label v-if="isCls && l.attach_to === 'Thiết bị'">{{ __("Attached equipment") }}
											<input :value="l.attach_equipment || ''" :disabled="!canEdit" class="form-control" :list="'nc-ng-dl-EQUIPMENT'" @focus="loadOptions('EQUIPMENT', '')" @change="commitEquipment(l, $event.target.value)" />
										</label>
										<label v-if="data.doc.norm_template">{{ __("Template item") }}
											<select :value="l.template_item || ''" :disabled="!canEdit" class="form-control" @change="commit(l, 'template_item', $event.target.value)">
												<option value=""></option>
												<option v-for="t in data.template_items" :key="t.item_name" :value="t.item_name">{{ t.item_name }}</option>
											</select>
										</label>
										<label>{{ __("Exclusion reason") }}
											<select :value="l.exclude_reason || ''" :disabled="!canEdit" class="form-control" @change="commit(l, 'exclude_reason', $event.target.value)">
												<option value=""></option>
												<option v-for="r in data.options.exclude_reason" :key="r" :value="r">{{ r }}</option>
											</select>
										</label>
										<label v-if="canEdit && l.step_removed">{{ __("Attach to") }}
											<select class="form-control" required @change="reassign(l, $event.target.value)">
												<option value="">{{ __("Choose a step") }}</option>
												<option v-for="s in data.steps" :key="s.step_id" :value="s.step_id">{{ s.step_id }} · {{ s.step_title }}</option>
												<option value="__service__">{{ __("Whole service") }}</option>
											</select>
										</label>
										<button v-if="can('delete_line') && (!l.procedure_resource_row || l.step_removed)" type="button" class="btn btn-default btn-xs" :disabled="busy" @click="deleteLine(l)">{{ __("Delete line") }}</button>
									</td>
								</tr>
							</template>
						</template>
					</tbody>
				</table>
			</div>

			<section v-if="data.doc.norm_template && data.template_items.length" class="nc-ng__summary" :aria-label="__('Template items')">
				<h4 class="nc-ng__h">{{ __("Template items") }} ({{ data.doc.norm_template }})</h4>
				<table class="nc-ng__table">
					<thead>
						<tr>
							<th scope="col">{{ __("Item") }}</th>
							<th scope="col">{{ __("Component") }}</th>
							<th scope="col">{{ __("Default cost level") }}</th>
							<th scope="col">{{ __("Mandatory") }}</th>
							<th scope="col">{{ __("Status") }}</th>
						</tr>
					</thead>
					<tbody>
						<tr v-for="t in data.template_items" :key="t.item_name">
							<th scope="row">{{ t.item_name }}</th>
							<td>{{ compLabel(t.component) }}</td>
							<td>{{ levelLabel(t.default_cost_level) }}</td>
							<td>{{ t.is_mandatory ? __("Yes") : "" }}</td>
							<td>
								<span v-if="t.satisfied" class="indicator-pill green">{{ __("Present") }}</span>
								<button v-else type="button" class="nc-ng__link" @click="showItem(t.item_name)"><span class="indicator-pill orange">{{ __("Missing") }}</span></button>
							</td>
						</tr>
					</tbody>
				</table>
			</section>

			<section class="nc-ng__summary" :aria-label="__('Provisional direct cost')">
				<h4 class="nc-ng__h">{{ __("Provisional direct cost") }}<span v-if="data.summary.parameter_set"> ({{ data.summary.parameter_set }})</span></h4>
				<div v-if="data.summary.incomplete" class="nc-ng__warn" role="note">
					{{ __("Incomplete: some lines have no price or are not linked") }}
					<template v-for="l in missingLines" :key="l.line_id">
						<button type="button" class="nc-ng__link nc-ng__chip" @click="focusLine(l.line_id)">{{ resName(l) }}</button>
					</template>
				</div>
				<table class="nc-ng__table nc-ng__sumtable">
					<thead>
						<tr>
							<th scope="col">{{ __("Step") }}</th>
							<th v-for="c in data.options.component" :key="c" scope="col" class="num">{{ compLabel(c) }}</th>
							<th scope="col" class="num">{{ __("Total") }}</th>
						</tr>
					</thead>
					<tbody>
						<tr v-for="(comps, key) in data.summary.by_step_component" :key="key">
							<th v-if="key === 'service'" scope="row">{{ __("Whole service") }}</th>
							<th v-else-if="!data.steps.some((s) => s.step_id === key)" scope="row" class="text-muted">{{ __("{0} (removed)", [key]) }}</th>
							<th v-else scope="row">{{ stepTitle(key) }}</th>
							<td v-for="c in data.options.component" :key="c" class="num">{{ comps[c] && Number(comps[c]) ? vnd(comps[c]) : "–" }}</td>
							<td class="num">{{ vnd(rowTotal(comps)) }}</td>
						</tr>
						<tr class="nc-ng__strong">
							<th scope="row">{{ __("Total") }}</th>
							<td v-for="c in data.options.component" :key="c" class="num">{{ data.summary.by_component[c] && Number(data.summary.by_component[c]) ? vnd(data.summary.by_component[c]) : "–" }}</td>
							<td class="num">{{ vnd(data.summary.total) }}</td>
						</tr>
					</tbody>
				</table>
				<p class="text-muted nc-ng__small">{{ __("For reference only; the official cost is calculated in the costing run.") }}</p>
			</section>
		</template>
	</div>
</template>

<script>
const API = "normcore.api.norm.";
// Màu chỉ báo theo design.md mục 3
const STATE_COLOR = { "Nháp": "gray", "Đã xác nhận chuyên môn": "blue", "Đã khóa": "green", "Đã thay thế": "darkgrey" };
const COMP_LABEL = { LABOR: "Nhân lực", DRUG: "Thuốc và hóa chất", SUPPLY: "Vật tư", EQUIPMENT: "Thiết bị", INFRA: "Hạ tầng", UTILITY: "Tiện ích" };
const MATERIAL = ["DRUG", "SUPPLY"];
const NO_PRICE = "Chưa có đơn giá"; // trùng normcore.api.norm.NO_PRICE
// Cột tùy chọn của lưới (nguyên tắc 8, bản 1.2): mặc định chỉ hiện cột thiết yếu. `cls`: chỉ có ở dịch vụ cận lâm sàng.
const OPTIONAL_COLS = [
	{ key: "component", label: () => __("Component"), on: true },
	{ key: "wastage", label: () => __("Wastage %"), on: true },
	{ key: "level", label: () => __("Cost level"), hint: () => __("How often the cost occurs: per result, tube, batch, day or period"), on: false, cls: true },
	{ key: "k", label: () => __("Apply k"), hint: () => __("Multiply by the number of tests actually run per reported result"), on: false, cls: true },
	{ key: "headcount", label: () => __("Headcount"), on: false },
	{ key: "authority", label: () => __("Authority norm"), on: false },
	{ key: "applied", label: () => __("Applied qty"), on: false },
	{ key: "basis", label: () => __("Basis"), on: false },
	{ key: "excluded", label: () => __("Excluded"), on: false },
	{ key: "line", label: () => __("Line"), on: false },
];
const COLS_KEY = "nc_norm_grid_cols";

function defaultCols() {
	const out = {};
	OPTIONAL_COLS.forEach((c) => (out[c.key] = c.on));
	return out;
}

// Lựa chọn cột chỉ là tiện ích hiển thị theo từng trình duyệt; lỗi đọc/ghi thì dùng mặc định.
function loadCols() {
	const cols = defaultCols();
	try {
		const saved = JSON.parse(window.localStorage.getItem(COLS_KEY) || "{}");
		Object.keys(cols).forEach((k) => {
			if (typeof saved[k] === "boolean") cols[k] = saved[k];
		});
	} catch (e) {
		// bỏ qua
	}
	return cols;
}

function messageLines(r) {
	if (!r || !r._server_messages) return [];
	try {
		return JSON.parse(r._server_messages)
			.map((m) => (typeof m === "string" && m.startsWith("{") ? JSON.parse(m).message : m))
			.flatMap((m) => String(m).split(/<br\s*\/?>/i))
			.map((m) => m.replace(/<[^>]*>/g, "").trim())
			.filter(Boolean);
	} catch (e) {
		return [];
	}
}

export default {
	name: "NormGrid",
	props: { initialName: { type: String, default: "" } },
	emits: ["loaded"],
	data() {
		return {
			name: this.initialName,
			data: null,
			loading: false,
			error: "",
			busy: false,
			rowError: {},
			actionError: null,
			q: "",
				compFilter: "",
				levelFilter: "",
				copy: null,
				copyResult: null,
onlyAttention: false,
			showExcluded: true,
			collapsed: {},
			detail: "",
			add: null,
			resourceOptions: {},
			pending: null,
			reason: "",
			col: loadCols(),
			};
	},
	computed: {
		actions() {
			return this.data ? this.data.actions : [];
		},
		canEdit() {
			return this.actions.includes("save_line");
		},
			isCls() {
				return !!(this.data && this.data.meta.is_paraclinical);
			},
			colExtra() {
				return this.isCls ? 2 : 0;
			},
			setBlockers() {
				return this.data ? this.data.set_blockers : [];
			},
			attachOptions() {
				const all = this.data ? this.data.options.attach_to : [];
				return this.data && this.data.doc.test_system ? all : all.filter((a) => a !== "Hệ thống xét nghiệm");
			},
			hasPlaceholder() {
				return !!this.data && this.data.groups.some((g) => g.lines.some((l) => l.placeholder));
			},
			needTpt() {
				if (!this.data || !this.data.doc.test_system || Number(this.data.doc.tests_per_tube) > 0) return false;
				return this.data.groups.some((g) => g.lines.some((l) => l.cost_level === "TUBE" && !l.excluded));
			},
			closed() {
				return this.data && ["Đã khóa", "Đã thay thế"].includes(this.data.doc.status);
			},
			optionalCols() {
				return OPTIONAL_COLS.filter((c) => !c.cls || this.isCls).map((c) => ({ key: c.key, label: c.label(), hint: c.hint ? c.hint() : "" }));
			},
			shownOptional() {
				return this.optionalCols.filter((c) => this.col[c.key]).length;
			},
			// Số cột đứng trước cột "Thành tiền tạm tính" (để tính colspan của hàng nhóm, hàng lỗi, hàng chi tiết)
			leadCols() {
				const on = (k) => (this.col[k] ? 1 : 0);
				const cls = this.isCls ? on("level") + on("k") : 0;
				return 3 + on("line") + on("component") + cls + on("headcount") + on("authority") + on("applied") + on("wastage") + on("basis") + on("excluded");
			},
			missingLines() {
				if (!this.data) return [];
				return this.data.groups.flatMap((g) => g.lines).filter((l) => !l.excluded && (l.unlinked || (l.cost && l.cost.missing === NO_PRICE)));
			},
		removedCount() {
			return this.data ? this.data.groups.filter((g) => g.removed).reduce((n, g) => n + g.lines.length, 0) : 0;
		},
		changeStrip() {
			return !!(this.data && this.data.doc.status === "Nháp" && this.data.doc.previous_version && (this.removedCount || this.data.steps_without_lines.length));
		},
		blockers() {
			return this.data ? this.data.blockers : [];
		},
		blockerIds() {
			return new Set(this.blockers.map((b) => b.line_id));
		},
		totalLines() {
			return this.data ? this.data.groups.reduce((n, g) => n + g.lines.length, 0) : 0;
		},
		groups() {
			if (!this.data) return [];
			const text = this.q.trim().toLowerCase();
			return this.data.groups.map((g, i) => {
				const step = this.data.steps.find((s) => s.step_id === g.step_id);
				const lines = g.lines.filter((l) => {
					if (this.compFilter && l.component !== this.compFilter) return false;
					if (this.levelFilter && l.cost_level !== this.levelFilter) return false;
					if (!this.showExcluded && l.excluded) return false;
					if (this.onlyAttention && !(this.blockerIds.has(l.line_id) || l.duplicate_of.length || l.unlinked || l.placeholder || l.qc_conflict)) return false;
					if (text && !(l.line_id.toLowerCase().includes(text) || (l.resource || "").toLowerCase().includes(text))) return false;
					return true;
				});
				return { key: g.removed ? "removed" : g.step_id || "service", step_id: g.step_id, removed: !!g.removed, title: g.title, phase: step ? step.phase : "", lines, total: g.total };
			});
		},
	},
	mounted() {
		if (this.name) this.load(this.name);
	},
	methods: {
		stateColor: (s) => STATE_COLOR[s] || "gray",
		compLabel: (c) => COMP_LABEL[c] || c,
		isMaterial: (l) => MATERIAL.includes(l.component),
		levelLabel(v) {
			const o = this.data && this.data.options.cost_level.find((x) => x.value === v);
			return o ? o.label : v || "";
		},
		levelSuffix: (l) => ({ TUBE: __("/tube"), BATCH: __("/batch"), DAY: __("/day"), PERIOD: __("/year") })[l.cost_level] || "",
		// DI-17: chỉ dòng Theo kết quả, thuốc/vật tư, bộ có hệ thống mới bật được nhân k
		kAllowedFor(component, level) {
			return !!(this.isCls && this.data.doc.test_system && (level || "RESULT") === "RESULT" && MATERIAL.includes(component));
		},
		kAllowed(l) {
			return this.kAllowedFor(l.component, l.cost_level);
		},
		can(a) {
			return this.actions.includes(a);
		},
		// "AB-ONG — Ống lấy máu" → tên trước, mã mờ phía sau (nguyên tắc 5: chữ dễ hiểu)
		resName(l) {
			const parts = String(l.resource_label || l.resource || "").split(" — ");
			return parts.length > 1 ? parts.slice(1).join(" — ") : parts[0];
		},
		resCode(l) {
			const parts = String(l.resource_label || "").split(" — ");
			return parts.length > 1 && parts[0] !== parts.slice(1).join(" — ") ? parts[0] : "";
		},
		stepTitle(key) {
			const s = this.data.steps.find((x) => x.step_id === key);
			return s && s.step_title ? s.step_title : key;
		},
		vnd(v, digits) {
			return this.money(v, digits) + " đ";
		},
		saveCols() {
			try {
				window.localStorage.setItem(COLS_KEY, JSON.stringify(this.col));
			} catch (e) {
				// bỏ qua
			}
		},
		toggleCol(key, on) {
			this.col[key] = !!on;
			this.saveCols();
		},
		setCols(preset) {
			const base = defaultCols();
			Object.keys(base).forEach((k) => (this.col[k] = preset === "all" ? true : base[k]));
			this.saveCols();
		},
		closeMenus() {
			if (this.$refs.menu) this.$refs.menu.open = false;
		},
		num(v) {
			return v === null || v === undefined || v === "" ? "" : format_number(Number(v), null, 2);
		},
		money(v, digits) {
			return format_number(Number(v || 0), null, digits || 0);
		},
		rowTotal(comps) {
			return Object.values(comps).reduce((s, v) => s + Number(v), 0);
		},
		doctypeOf(component) {
			return this.data.options.resource_doctype_by_component[component];
		},
		// Gọi API whitelisted; lỗi máy chủ hiện ở dải role="alert", không mở hộp thoại của Desk.
		call(method, args) {
			let serverError = null;
			return Promise.resolve(
				frappe.call({ method: API + method, args, freeze: false, silent: true, error(r) { serverError = r; } })
			)
				.then((r) => r.message)
				.catch((e) => {
					const r = serverError || (e && e.responseJSON) || e;
					const err = new Error(messageLines(r).join(" ") || __("Could not complete the request. See the message from the server."));
					err.lines = messageLines(r);
					err.status = e && e.status;
					throw err;
				});
		},
		open(name) {
			frappe.set_route("norm-grid", name);
		},
		load(name) {
			this.name = name;
			this.loading = true;
			this.error = "";
			return this.call("get_norm_set", { name })
				.then((d) => this.show(d))
				.catch((e) => {
					this.data = null;
					this.error = e.status === 403 ? __("You do not have permission to view this norm set.") : e.message;
				})
				.finally(() => (this.loading = false));
		},
		show(d) {
			this.data = d;
			this.name = d.doc.name;
			this.rowError = {};
			this.$emit("loaded", d.doc);
		},
		run(fn) {
			this.busy = true;
			this.actionError = null;
			return fn().finally(() => (this.busy = false));
		},
		// Sửa một ô: gửi cả giá trị đổi của dòng (FR-NORM-003..014); lỗi → viền lỗi dưới dòng, lưới trở về giá trị đã lưu.
		commit(line, field, value, allowDuplicate) {
			const values = { [field]: value };
			if (field === "component") {
				values.resource_doctype = this.doctypeOf(value);
				values.resource = null;
			}
			return this.run(() =>
				this.call("save_line", { norm_set: this.name, values, line_id: line.line_id, allow_duplicate: allowDuplicate ? 1 : 0 })
					.then((r) => {
						if (r.saved) return this.show(r.norm_set);
						const others = r.duplicates.map((d) => d.line_id).join(", ");
						frappe.confirm(__("This resource is already in {0} of the same step. Save anyway?", [others]), () => this.commit(line, field, value, true), () => this.load(this.name));
					})
					.catch((e) => {
						this.rowError = { [line.line_id]: e.lines.join(" ") || e.message };
						return this.reloadKeepingError();
					})
			);
		},
		// Các hàm API của FEAT-034 gọi qua `cls` (cùng đường `call`, cùng ràng buộc normcore.api.norm.*)
		cls(method, args) {
			return this.call(method, args);
		},
		commitLevel(line, value) {
			const values = { cost_level: value };
			if (value !== "RESULT" && line.apply_k) values.apply_k = 0;
			if (["DAY", "PERIOD"].includes(value) && !line.attach_to) {
				if (this.data.doc.test_system) values.attach_to = "Hệ thống xét nghiệm";
				this.detail = line.line_id;
			}
			return this.commitValues(line, values);
		},
		commitValues(line, values) {
			return this.run(() =>
				this.call("save_line", { norm_set: this.name, values, line_id: line.line_id })
					.then((r) => this.show(r.norm_set))
					.catch((e) => {
						this.rowError = { [line.line_id]: e.lines.join(" ") || e.message };
						return this.reloadKeepingError();
					})
			);
		},
		toggleK(line, ev) {
			if (!this.canEdit || !this.kAllowed(line)) {
				ev.target.checked = !!line.apply_k;
				return;
			}
			return this.commitValues(line, { apply_k: ev.target.checked ? 1 : 0 });
		},
		commitEquipment(line, text) {
			return this.resolveResource("EQUIPMENT", text).then((value) => {
				if (value === null) {
					this.rowError = { [line.line_id]: __("Resource not found: {0}", [text]) };
					return this.reloadKeepingError();
				}
				return this.commit(line, "attach_equipment", value || null);
			});
		},
		saveTpt(value) {
			return this.run(() =>
				this.cls("save_head", { norm_set: this.name, values: { tests_per_tube: Number(value || 0) } })
					.then((d) => this.show(d))
					.catch((e) => (this.actionError = { lines: this.toActionLines(e) }))
			);
		},
		openCopy() {
			this.copyResult = null;
			this.copy = { target: "", error: "" };
		},
		runCopy() {
			const f = this.copy;
			return this.run(() =>
				this.cls("copy_norm_set", { source: this.name, test_system: f.target })
					.then((r) => {
						this.copy = null;
						if (r.message) frappe.show_alert({ message: r.message, indicator: "blue" });
						if (r.skipped && r.skipped.length) {
							this.copyResult = r;
							return;
						}
						frappe.show_alert({ message: __("Created {0}", [r.name]), indicator: "green" });
						this.open(r.name);
					})
					.catch((e) => (f.error = e.lines.join(" ") || e.message))
			);
		},
		exportExcel() {
			window.open("/api/method/normcore.api.norm.export_norm_set?name=" + encodeURIComponent(this.name));
		},
		showItem(item) {
			this.collapsed = {};
			this.q = "";
			this.onlyAttention = true;
			this.$nextTick(() => {
				const l = this.data.groups.flatMap((g) => g.lines).find((x) => x.template_item === item);
				if (l) this.focusLine(l.line_id);
			});
		},
		reloadKeepingError() {
			const keep = this.rowError;
			return this.call("get_norm_set", { name: this.name }).then((d) => {
				this.data = d;
				this.rowError = keep;
			});
		},
		toggleExcluded(line, on) {
			return this.commit(line, "is_excluded", on ? 1 : 0);
		},
		confirmLine(line) {
			return this.run(() =>
				this.call("confirm_line", { norm_set: this.name, line_id: line.line_id })
					.then((d) => {
						this.show(d);
						frappe.show_alert({ message: __("Confirmed {0}", [line.line_id]), indicator: "green" });
					})
					.catch((e) => (this.rowError = { [line.line_id]: e.message }))
			);
		},
		deleteLine(line) {
			return this.run(() =>
				this.call("delete_line", { norm_set: this.name, line_id: line.line_id })
					.then((d) => this.show(d))
					.catch((e) => (this.rowError = { [line.line_id]: e.message }))
			);
		},
		// Gợi ý nguồn lực lấy từ máy chủ (search_resources), không kiểm liên kết ở trình duyệt trên DocType người dùng không được đọc.
		loadOptions(component, txt) {
			return this.call("search_resources", { norm_set: this.name, component, txt: txt || "" })
				.then((rows) => (this.resourceOptions = { ...this.resourceOptions, [component]: rows }))
				.catch(() => {});
		},
		// Chữ người dùng nhập/chọn (nhãn hoặc mã) → mã nguồn lực; trống = bỏ liên kết.
		resolveResource(component, text) {
			const t = (text || "").trim().toLowerCase();
			if (!t) return Promise.resolve("");
			return this.loadOptions(component, text).then(() => {
				const rows = this.resourceOptions[component] || [];
				const hit = rows.find((o) => o.label.toLowerCase() === t || o.value.toLowerCase() === t);
				return hit ? hit.value : null;
			});
		},
		commitResource(line, text) {
			return this.resolveResource(line.component, text).then((value) => {
				if (value === null) {
					this.rowError = { [line.line_id]: __("Resource not found: {0}", [text]) };
					return this.reloadKeepingError();
				}
				if (value !== (line.resource || "")) return this.commit(line, "resource", value);
			});
		},
		openAddFor(step) {
			this.openAdd();
			this.add.target = step;
		},
		focusRemoved() {
			this.collapsed = { ...this.collapsed, removed: false };
			this.$nextTick(() => {
				const g = this.groups.find((x) => x.removed);
				if (g && g.lines.length) this.focusLine(g.lines[0].line_id);
			});
		},
		reassign(line, target) {
			if (!target) return;
			const values = target === "__service__" ? { service_level: 1, step_id: null } : { step_id: target, service_level: 0 };
			return this.run(() =>
				this.call("save_line", { norm_set: this.name, values, line_id: line.line_id, allow_duplicate: 1 })
					.then((r) => {
						this.show(r.norm_set);
						frappe.show_alert({ message: __("Moved {0} to {1}", [line.line_id, target === "__service__" ? __("Whole service") : target]), indicator: "green" });
					})
					.catch((e) => {
						this.rowError = { [line.line_id]: e.lines.join(" ") || e.message };
						return this.reloadKeepingError();
					})
			);
		},
		openAdd() {
			this.add = { component: "SUPPLY", resourceText: "", target: "", headcount: 1, hospital_qty: null, uom: "", basis: "Ước tính", cost_level: "RESULT", apply_k: false, attach_to: "", attach_equipment: "", error: "" };
		},
		submitAdd() {
			const f = this.add;
			return this.resolveResource(f.component, f.resourceText).then((resource) => {
				if (resource === null) {
					f.error = __("Resource not found: {0}", [f.resourceText]);
					return;
				}
				return this.sendAdd(f, resource || null);
			});
		},
		sendAdd(f, resource) {
			const values = {
				component: f.component,
				resource_doctype: this.doctypeOf(f.component),
				resource,
				hospital_qty: f.hospital_qty,
				uom: f.uom,
				basis: f.basis,
			};
			if (f.component === "LABOR") values.headcount = f.headcount;
			if (this.isCls) {
				values.cost_level = f.cost_level;
				if (f.apply_k && this.kAllowedFor(f.component, f.cost_level)) values.apply_k = 1;
				if (["DAY", "PERIOD"].includes(f.cost_level) && f.attach_to) {
					values.attach_to = f.attach_to;
					if (f.attach_to === "Thiết bị") values.attach_equipment = f.attach_equipment || null;
				}
			}
			if (f.target === "__service__") values.service_level = 1;
			else values.step_id = f.target;
			const send = (allow) =>
				this.run(() =>
					this.call("save_line", { norm_set: this.name, values, allow_duplicate: allow ? 1 : 0 })
						.then((r) => {
							if (r.saved) {
								this.add = null;
								return this.show(r.norm_set);
							}
							const others = r.duplicates.map((d) => d.line_id).join(", ");
							frappe.confirm(__("This resource is already in {0} of the same step. Save anyway?", [others]), () => send(true));
						})
						.catch((e) => (f.error = e.lines.join(" ") || e.message))
				);
			return send(false);
		},
		startAction(a) {
			this.actionError = null;
			const msg = {
				confirm_set: __("After confirming, the set cannot be edited until Finance returns it."),
				lock_set: __("After locking, the norm set can no longer be edited and is used for costing."),
				new_version: this.data.doc.newer_procedure
					? __("Create a draft of version {0} from procedure {1}? Lines of existing steps are carried over; lines of removed steps are flagged.", [this.data.doc.version_no + 1, this.data.doc.newer_procedure])
					: __("Create a draft of version {0} from this set?", [this.data.doc.version_no + 1]),
			};
			this.pending = { action: a, message: msg[a], needsReason: a === "return_set" };
			this.reason = "";
		},
		runAction() {
			const p = this.pending;
			const args = { norm_set: this.name };
			if (p.action === "return_set") args.reason = this.reason;
			return this.run(() =>
				this.call(p.action, args)
					.then((d) => {
						this.pending = null;
						if (p.action === "new_version") {
							if (d.existing) frappe.msgprint(d.message);
							else if (d.procedure) {
								frappe.msgprint(
									[
										__("Carried over: {0} lines ({1})", [d.carried.length, d.carried.join(", ")]),
										__("Removed step: {0} lines", [d.removed.length]) + " (" + d.removed_steps.join(", ") + ")",
										__("Steps without lines") + ": " + (d.steps_without_lines.join(", ") || "-"),
									].join("<br>"),
									__("Created {0}", [d.name])
								);
							}
							return this.open(d.name);
						}
						this.show(d);
						frappe.show_alert({ message: __("Moved to {0}", [__(d.doc.status)]), indicator: "green" });
						this.$nextTick(() => this.$refs.state && this.$refs.state.focus());
					})
					.catch((e) => {
						this.pending = null;
						this.actionError = { lines: this.toActionLines(e) };
					})
			);
		},
		// "L002: Chưa xác nhận, ..." → một hàng bấm được, cuộn tới dòng đó
		toActionLines(e) {
			return (e.lines.length ? e.lines : [e.message]).map((text) => {
				const m = /^(L\d+)\b/.exec(text);
				return { text, line_id: m ? m[1] : "", tpt: /Số xét nghiệm bình quân/.test(text) };
			});
		},
		focusTpt() {
			this.actionError = null;
			this.$nextTick(() => this.$refs.tpt && this.$refs.tpt.focus());
		},
		focusLine(id) {
			this.collapsed = {};
			this.$nextTick(() => {
				const el = document.getElementById("nc-ng-" + id);
				if (el) {
					el.scrollIntoView({ block: "center" });
					const b = el.querySelector(".nc-ng__more") || el.querySelector("button");
					if (b) b.focus();
				}
			});
		},
		toggleAll() {
			const open = this.groups.some((g) => !this.collapsed[g.key]);
			const next = {};
			this.groups.forEach((g) => (next[g.key] = open));
			this.collapsed = next;
		},
	},
};
</script>

<style scoped>
.nc-ng {
	color: var(--text-color);
	background: var(--card-bg);
	border: 1px solid var(--border-color);
	border-radius: var(--border-radius-md);
	padding: var(--padding-lg);
}
.nc-ng__head {
	background: var(--card-bg);
	display: flex;
	justify-content: space-between;
	gap: var(--padding-md);
	flex-wrap: wrap;
	margin-bottom: var(--margin-md);
}
.nc-ng__title,
.nc-ng__actions,
.nc-ng__filters,
.nc-ng__form {
	display: flex;
	gap: var(--padding-sm);
	align-items: center;
	flex-wrap: wrap;
	margin-bottom: var(--margin-sm);
}
.nc-ng__notice,
.nc-ng__warn {
	background: var(--subtle-fg, var(--bg-light-gray));
	border-radius: var(--border-radius);
	padding: var(--padding-sm) var(--padding-md);
	margin-bottom: var(--margin-sm);
}
.nc-ng__warn {
	border-left: 3px solid var(--yellow-500, var(--primary));
}
.nc-ng__error {
	color: var(--red-600, var(--text-color));
	border-left: 3px solid var(--red-500, var(--text-color));
	padding: var(--padding-xs) var(--padding-sm);
	margin-bottom: var(--margin-sm);
}
.nc-ng__small {
	font-size: var(--text-xs);
}
.nc-ng__q {
	max-width: 260px;
}
.nc-ng__comp {
	max-width: 200px;
}
.nc-ng__scroll {
	overflow: auto;
	max-width: 100%;
	max-height: 70vh;
	border: 1px solid var(--border-color);
	border-radius: var(--border-radius-md);
}
.nc-ng__table thead th {
	position: sticky;
	top: 0;
	z-index: 2;
	background: var(--card-bg);
	color: var(--text-muted);
	font-weight: var(--weight-medium, 500);
}
.nc-ng__table thead th.nc-ng__first {
	left: 0;
	z-index: 3;
}
.nc-ng__table .nc-ng__first {
	min-width: 240px;
	max-width: 420px;
	white-space: normal;
}
.nc-ng__table tbody .nc-ng__first {
	font-weight: normal;
}
.nc-ng__res {
	font-weight: var(--weight-medium, 500);
}
.nc-ng__res-input {
	min-width: 220px;
	width: 100%;
}
.nc-ng__menu {
	position: relative;
	display: inline-block;
}
.nc-ng__menu > summary {
	list-style: none;
	cursor: pointer;
}
.nc-ng__menu > summary::-webkit-details-marker {
	display: none;
}
.nc-ng__menu-list {
	position: absolute;
	right: 0;
	z-index: 5;
	min-width: 240px;
	margin-top: var(--margin-xs);
	padding: var(--padding-xs);
	background: var(--card-bg);
	border: 1px solid var(--border-color);
	border-radius: var(--border-radius-md);
	box-shadow: var(--shadow-md, none);
	display: flex;
	flex-direction: column;
}
.nc-ng__menu-item {
	display: block;
	width: 100%;
	margin: 0;
	padding: var(--padding-sm);
	border: 0;
	border-radius: var(--border-radius-sm, var(--border-radius));
	background: none;
	color: var(--text-color);
	text-align: left;
	text-decoration: none;
	font-weight: normal;
}
.nc-ng__menu-item:hover,
.nc-ng__menu-item:focus-visible {
	background: var(--subtle-fg, var(--bg-light-gray));
}
.nc-ng__presets {
	display: flex;
	gap: var(--padding-xs);
	padding: var(--padding-xs) var(--padding-sm) var(--padding-sm);
	border-bottom: 1px solid var(--border-color);
	margin-bottom: var(--margin-xs);
}
.nc-ng__hint {
	display: block;
	white-space: normal;
}
.nc-ng__chip {
	margin-left: var(--margin-sm);
	text-decoration: underline;
	text-underline-offset: 2px;
}
.nc-ng__table {
	width: 100%;
	border-collapse: collapse;
	font-variant-numeric: tabular-nums;
}
.nc-ng__table th,
.nc-ng__table td {
	border-bottom: 1px solid var(--border-color);
	padding: var(--padding-xs) var(--padding-sm);
	text-align: left;
	vertical-align: middle;
	white-space: nowrap;
}
.nc-ng__table .num {
	text-align: right;
}
.nc-ng__table tbody th[scope="row"] {
	position: sticky;
	left: 0;
	background: var(--card-bg);
}
.nc-ng__group td {
	background: var(--subtle-fg, var(--bg-light-gray));
}
.nc-ng__row--off {
	color: var(--text-muted);
}
.nc-ng__row--ai {
	background: var(--subtle-fg, var(--bg-light-gray));
}
.nc-ng__list {
	margin: var(--margin-xs) 0 var(--margin-sm) var(--margin-md);
}
.nc-ng__row--hold {
	background: var(--bg-yellow, var(--subtle-fg));
}
.nc-ng__need {
	border-color: var(--orange-500, var(--primary));
}
.nc-ng__cell {
	border-color: transparent;
	background: transparent;
	min-width: 70px;
	height: 28px;
	padding: 0 var(--padding-xs);
}
.nc-ng__cell:hover,
.nc-ng__cell:focus {
	border-color: var(--border-color);
}
.nc-ng__strong {
	font-weight: var(--weight-bold, bold);
}
.nc-ng__link {
	background: none;
	border: 0;
	padding: 0;
	color: var(--text-color);
	text-align: left;
}
.nc-ng__link:focus-visible,
.nc-ng button:focus-visible {
	outline: 2px solid var(--focus, var(--primary));
	outline-offset: 1px;
}
.nc-ng__detail td {
	background: var(--subtle-fg, var(--bg-light-gray));
	white-space: normal;
}
.nc-ng__detail label {
	display: inline-block;
	margin-right: var(--margin-md);
	vertical-align: top;
}
.nc-ng__summary {
	margin-top: var(--margin-lg);
}
.nc-ng__h {
	font-size: var(--text-md);
}
</style>
