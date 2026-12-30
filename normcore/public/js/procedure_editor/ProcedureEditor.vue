<template>
	<div class="nc-pe">
		<ProcedureCompare v-if="compare" :base="compare.base" :target="compare.target" @route="routeCompare" @close="closeCompare" />
		<div v-show="!compare" class="nc-pe__page">
			<div v-if="!doc || showPicker" class="nc-pe__bar">
				<label class="sr-only" for="nc-pe-select">{{ __("Select a procedure") }}</label>
				<select id="nc-pe-select" v-model="selected" class="form-control nc-pe__select" @change="load(selected)">
					<option value="">{{ __("Select a procedure") }}</option>
					<option v-for="p in procedures" :key="p.name" :value="p.name">{{ p.name }} ({{ __(p.workflow_state) }})</option>
				</select>
				<button v-if="canCreate && !doc" class="btn btn-default" type="button" @click="startNew">
					{{ __("Create procedure") }}
				</button>
			</div>


			<div v-if="error" class="nc-pe__error" role="alert">
				{{ error }}
				<a v-if="existing" href="#" @click.prevent="load(existing)">{{ existing }}</a>
			</div>
			<div v-if="loading && !doc" class="text-muted" role="status">{{ __("Loading...") }}</div>
			<div v-if="!doc && !loading" class="nc-pe__panel text-muted">{{ __("Pick a procedure to see its steps.") }}</div>

			<template v-if="doc">
				<header class="nc-pe__head">
					<ol v-if="stage" class="nc-pe__stages" :aria-label="__('Steps to build a procedure')">
						<li v-for="s in stages" :key="s.no" class="nc-pe__stage" :class="'nc-pe__stage--' + s.state" :aria-current="s.state === 'current' ? 'step' : null">
							<span class="nc-pe__stageno" aria-hidden="true">{{ s.state === "done" ? "✓" : s.no }}</span>{{ s.label }}
							<span v-if="s.state === 'done'" class="sr-only">({{ __("Done") }})</span>
						</li>
					</ol>
					<div class="nc-pe__headrow">
						<div class="nc-pe__headtext">
							<div class="nc-pe__meta">
								<span class="nc-pe__over">{{ doc.technical_service }} · {{ names.department || doc.department }}</span>
								<span class="nc-pe__pill" :class="'nc-pe__pill--' + stateColor(doc.workflow_state)">{{ __(doc.workflow_state) }} · {{ __("Version") }} {{ doc.version_no }}</span>
								<span v-if="doc.needs_review" class="nc-pe__pill nc-pe__pill--orange">{{ __("Needs review") }}</span>
							</div>
							<h2 class="nc-pe__title">{{ names.service || doc.technical_service }}</h2>
							<p class="nc-pe__sub">
								<template v-if="view === 'check'">{{ __("Errors block submission. Warnings do not.") }}</template>
								<template v-else-if="doc.can_edit"><template v-if="savedAt">{{ __("Saved at {0}.", [savedAt]) }} </template>{{ __("Every change is recorded in the history.") }}</template>
								<template v-else-if="closed">{{ __("This procedure is issued or closed and cannot be edited. Create a new version in the revision function.") }}</template>
								<template v-else-if="doc.workflow_state !== draft">{{ __("This procedure is awaiting approval and cannot be edited.") }}</template>
								<template v-else>{{ __("You can only view this procedure.") }}</template>
							</p>
						</div>
						<div class="nc-pe__row">
							<button v-if="view === 'check'" type="button" class="btn btn-default" @click="closeCheck">{{ __("Back to editor") }}</button>
							<button v-if="doc && doc.can_edit" class="btn btn-default nc-pe__check" type="button" :disabled="checking" :aria-busy="checking ? 'true' : 'false'" @click="runConsistency">
								{{ checking ? __("Checking…") : view === "check" && consistency ? __("Check again") : __("Check consistency") }}
							</button>
							<button v-if="canSubmit && view !== 'check'" type="button" class="btn btn-primary" @click="openCheck">{{ __(submitAction) }}</button>
							<details ref="menu" class="nc-pe__menu" @keydown.esc="closeMenu">
								<summary class="btn btn-default">{{ __("More actions") }}</summary>
								<div class="nc-pe__menu-list" @click="closeMenu">
									<button v-if="canRevise" type="button" class="nc-pe__menu-item" :disabled="busy" @click="revise">{{ __("Revise") }}</button>
									<button v-if="doc.version_no > 1 || doc.previous_version" type="button" class="nc-pe__menu-item" @click="openCompare">{{ __("Compare versions") }}</button>
									<button type="button" class="nc-pe__menu-item" @click="download('download_pdf')">{{ __("Print PDF") }}</button>
									<button type="button" class="nc-pe__menu-item" @click="download('download_docx')">{{ __("Download DOCX") }}</button>
									<button type="button" class="nc-pe__menu-item" @click="openService">{{ __("Back to service") }}</button>
									<button type="button" class="nc-pe__menu-item" @click="openHistory">{{ __("View change history") }}</button>
									<button v-if="canCreate" type="button" class="nc-pe__menu-item" @click="pickCopy">{{ __("Copy from this procedure") }}</button>
									<button v-if="canCreate" type="button" class="nc-pe__menu-item" @click="startNew">{{ __("Create procedure") }}</button>
									<button type="button" class="nc-pe__menu-item" @click="showPicker = !showPicker">{{ __("Open another procedure") }}</button>
									<button v-if="review && review.actions.includes(withdrawAction)" type="button" class="nc-pe__menu-item nc-pe__menu-item--danger" :disabled="busy" @click="withdraw">{{ __("Withdraw") }}</button>
								</div>
							</details>
						</div>
					</div>
				</header>

				<div v-if="reviewError" class="nc-pe__error" role="alert">{{ reviewError }}</div>
				<div v-if="review && review.last_reject && doc.workflow_state === draft" class="nc-pe__notice nc-pe__notice--warn" role="note">
					<strong>{{ __("Rejected by") }} {{ userName(review.last_reject.by) }}:</strong> {{ review.last_reject.reason }}
				</div>

				<!-- SCR-DSK-009: kiểm tra và gửi duyệt -->
				<div v-if="view === 'check' && doc.can_edit" class="nc-pe__cols">
					<div class="nc-pe__main">
						<section class="nc-pe__panel">
							<div class="nc-pe__meta"><h3 class="nc-pe__h2">{{ __("Must fix") }}</h3><span class="nc-pe__pill" :class="blockers.length ? 'nc-pe__pill--red' : 'nc-pe__pill--green'">{{ __("{0} error(s)", [blockers.length]) }}</span></div>
							<p class="nc-pe__sub">{{ blockers.length ? __("The procedure stays in draft until these are fixed.") : __("Nothing blocks submission.") }}</p>
							<ul class="nc-pe__issues">
								<li v-for="(b, n) in blockers" :key="'b' + n"><span class="nc-pe__mark nc-pe__mark--red" aria-hidden="true">✕</span><span class="nc-pe__issuetext">{{ b.text }}</span><button v-if="b.target" type="button" class="nc-pe__textbtn" @click="goTarget(b.target)">{{ __("Go to fix") }}</button></li>
							</ul>
						</section>
						<section class="nc-pe__panel">
							<div class="nc-pe__meta"><h3 class="nc-pe__h2">{{ __("Warnings") }}</h3><span class="nc-pe__pill" :class="warnings.length ? 'nc-pe__pill--orange' : 'nc-pe__pill--green'">{{ __("{0} warning(s)", [warnings.length]) }}</span></div>
							<p class="nc-pe__sub">{{ __("Worth a second look. You can still submit.") }}</p>
							<ul class="nc-pe__issues">
								<li v-for="(w, n) in warnings" :key="'w' + n"><span class="nc-pe__mark nc-pe__mark--orange" aria-hidden="true">!</span><span class="nc-pe__issuetext">{{ w.text }}</span><button v-if="w.target" type="button" class="nc-pe__textbtn" @click="goTarget(w.target)">{{ __("Go to fix") }}</button></li>
							</ul>
						</section>
						<section class="nc-pe__panel" role="region" aria-live="polite" :aria-label="__('Consistency check')">
							<div class="nc-pe__meta"><h3 class="nc-pe__h2">{{ __("Consistency check") }}</h3><span v-if="consistency" class="nc-pe__sub">{{ dateTime(consistency.checked_on) }}</span></div>
							<p v-if="checking" class="nc-pe__sub">{{ __("Checking…") }}</p>
							<p v-else-if="!consistency" class="nc-pe__sub">{{ __("Not checked yet. Use the Check consistency button above.") }}</p>
							<template v-if="consistency">
								<p v-if="consistencyStale" class="nc-pe__notice nc-pe__notice--warn">{{ __("Procedure changed since this check") }}</p>
								<p v-if="!ruleGroups.length && !noPrepStep" class="nc-pe__sub">{{ __("No inconsistency found by rules") }}</p>
								<p v-if="noPrepStep" class="nc-pe__notice nc-pe__notice--warn">{{ noPrepStep.message }}</p>
								<div v-for="g in ruleGroups" :key="g.kind">
									<h4 class="nc-pe__h4">{{ __(g.title) }}</h4>
									<ul class="nc-pe__issues">
										<li v-for="(i, n) in g.items" :key="g.kind + n">
											<span class="nc-pe__mark nc-pe__mark--orange" aria-hidden="true">!</span><span class="nc-pe__issuetext">{{ i.label }}</span>
											<button v-for="sid in i.step_ids" :key="sid" type="button" class="nc-pe__textbtn" @click="goStep(sid)">{{ sid }}</button>
										</li>
									</ul>
								</div>
								<div v-if="aiIssues">
									<h4 class="nc-pe__h4">{{ __("Possible conflicts with contraindications") }}</h4>
									<p v-if="!aiIssues.length" class="nc-pe__sub">{{ __("AI found no conflict with contraindications") }}</p>
									<div v-for="(i, n) in aiIssues" :key="'ai' + n" class="nc-pe__cite nc-pe__cite--ai">
										<div class="nc-pe__meta">
											<span class="nc-pe__pill nc-pe__pill--purple">{{ __("AI suggestion") }}</span>
											<button v-if="i.step_id" type="button" class="nc-pe__textbtn" @click="goStep(i.step_id)">{{ i.step_id }}</button>
											<button v-else-if="i.resource_row_id" type="button" class="nc-pe__textbtn" @click="goResource(i.resource_row_id)">{{ i.resource_row_id }}</button>
											<button v-else-if="i.section" type="button" class="nc-pe__textbtn" @click="goSection(i.section)">{{ sectionLabel(i.section) }}</button>
										</div>
										<p>{{ i.explanation }}</p>
										<blockquote class="nc-pe__quote">{{ i.excerpt }}</blockquote>
									</div>
									<p v-if="consistency.ai.rejected" class="nc-pe__sub">{{ __("{0} AI suggestions were discarded as invalid", [consistency.ai.rejected]) }}</p>
								</div>
								<p v-if="consistency.ai.status === 'failed'" class="nc-pe__notice nc-pe__notice--warn" role="alert">{{ consistency.ai.message }}</p>
								<p v-else-if="consistency.ai.status === 'skipped'" class="nc-pe__sub">{{ consistency.ai.message }}</p>
							</template>
						</section>
						<section v-if="passed.length" class="nc-pe__panel">
							<div class="nc-pe__meta"><h3 class="nc-pe__h2">{{ __("Passed") }}</h3><span class="nc-pe__pill nc-pe__pill--green">{{ __("{0} item(s)", [passed.length]) }}</span></div>
							<ul class="nc-pe__issues">
								<li v-for="p in passed" :key="p"><span class="nc-pe__mark nc-pe__mark--green" aria-hidden="true">✓</span><span class="nc-pe__issuetext">{{ p }}</span></li>
							</ul>
						</section>
					</div>
					<aside class="nc-pe__side">
						<section v-if="canSubmit" class="nc-pe__panel">
							<h3 class="nc-pe__h3">{{ __(submitAction) }}</h3>
							<button type="button" class="btn btn-primary" :disabled="busy || !!blockers.length" aria-describedby="nc-pe-submit-hint" @click="openAction(submitAction)">{{ __(submitAction) }}</button>
							<p id="nc-pe-submit-hint" class="nc-pe__sub">{{ blockers.length ? __("Fix {0} error(s) to submit.", [blockers.length]) : __("After submitting, the department head is notified.") }}</p>
						</section>
						<section class="nc-pe__panel">
							<h3 class="nc-pe__h3">{{ __("After submission") }}</h3>
							<ol class="nc-pe__after">
								<li><strong>{{ __("Department head") }}</strong><span>{{ __("Reviews deviations and unsupported items, then agrees or rejects.") }}</span></li>
								<li><strong>{{ __("Professional council") }}</strong><span>{{ __("Comments on each section and step. The secretary records the conclusion.") }}</span></li>
								<li><strong>{{ __("Director") }}</strong><span>{{ __("Enters the decision number and effective date, then issues.") }}</span></li>
							</ol>
							<p class="nc-pe__sub">{{ __("If rejected, the procedure returns to draft with the reason.") }}</p>
						</section>
					</aside>
				</div>

				<!-- SCR-DSK-009: trình soạn -->
				<template v-else-if="editing">
					<div v-if="pendingAi || deviationCount || noBasisCount || blockers.length || doc.ai_log" class="nc-pe__todo">
						<strong v-if="pendingAi || deviationCount || noBasisCount || blockers.length">{{ __("To handle before submitting") }}</strong>
						<button v-if="pendingAi" type="button" class="nc-pe__pill nc-pe__pill--purple" @click="nextSuggestion">{{ __("{0} AI suggestion(s)", [pendingAi]) }}<span class="sr-only"> · {{ __("Next suggestion") }}</span></button>
						<span v-if="deviationCount" class="nc-pe__pill nc-pe__pill--orange">{{ __("{0} deviation(s)", [deviationCount]) }}</span>
						<span v-if="noBasisCount" class="nc-pe__pill nc-pe__pill--red">{{ __("{0} unsupported", [noBasisCount]) }}</span>
						<button v-if="blockers.length" type="button" class="nc-pe__textbtn" @click="openCheck">{{ __("View {0} error(s)", [blockers.length]) }}</button>
						<button v-if="pendingAi" type="button" class="nc-pe__textbtn" :disabled="busy" @click="acceptAll">{{ __("Accept all") }}</button>
						<div v-if="doc.ai_log" class="nc-pe__ainote" role="note">
							{{ __("Drafted by AI. Section text was written by AI; check it before submitting.") }}
							<button v-if="doc.doctor_request" type="button" class="nc-pe__textbtn" :aria-expanded="showRequest ? 'true' : 'false'" @click="showRequest = !showRequest">{{ __("Request") }}</button>
							<blockquote v-if="showRequest" class="nc-pe__quote">{{ doc.doctor_request }}</blockquote>
						</div>
					</div>

					<div class="nc-pe__cols">
						<nav class="nc-pe__nav" :aria-label="__('Sections of the procedure')">
							<div class="nc-pe__over">{{ __("{0} sections", [doc.sections.length]) }}</div>
							<ul>
								<li v-for="s in doc.sections" :key="s.key">
									<button type="button" class="nc-pe__navbtn" :aria-current="activeKey === s.key ? 'true' : null" @click="openSection(s)">
										<span>{{ __(s.title || s.label) }}</span>
										<span v-if="s.key === 'steps'" class="nc-pe__navnote">{{ __("{0} step(s)", [doc.steps.length]) }}</span>
										<span v-else-if="isDirty(s.key)" class="nc-pe__navnote nc-pe__navnote--orange">{{ __("Not saved") }}</span>
										<span v-else-if="badge('section', s.label)" class="nc-pe__navnote nc-pe__navnote--orange">{{ __("{0} comment(s)", [badge("section", s.label)]) }}</span>
										<span v-else-if="relationsOf('section', s.label).length" class="nc-pe__navnote" :class="relClass(relationsOf('section', s.label)[0])">{{ __(relationsOf("section", s.label)[0]) }}</span>
									</button>
								</li>
							</ul>
						</nav>

						<section v-if="activeSection" class="nc-pe__main" :aria-label="__(activeSection.title || activeSection.label)">
							<div v-if="activeSection.key !== 'steps'" class="nc-pe__panel">
								<div class="nc-pe__meta">
									<h3 class="nc-pe__h2">{{ __(activeSection.title || activeSection.label) }}</h3>
									<span v-for="rel in allRelations('section', activeSection.label)" :key="rel" class="nc-pe__pill" :class="relPill(rel)">{{ __(rel) }}</span>
								</div>
								<textarea v-model="drafts[activeSection.key]" class="form-control nc-pe__text" rows="14" :aria-label="__(activeSection.title || activeSection.label)"></textarea>
								<div class="nc-pe__row">
									<button type="button" class="btn btn-primary" :disabled="busy || !isDirty(activeSection.key)" @click="saveSection(activeSection.key)">{{ __("Save section") }}</button>
									<span v-if="isDirty(activeSection.key)" class="nc-pe__sub">{{ __("Not saved") }}</span>
								</div>
							</div>

							<template v-else>
								<div class="nc-pe__headrow">
									<div><h3 class="nc-pe__h2">{{ __(activeSection.title || activeSection.label) }}</h3><p class="nc-pe__sub">{{ __("Drag or use Up and Down to reorder. Step codes never change.") }}</p></div>
									<button type="button" class="btn btn-default" @click="openForm('step')">{{ __("Add step") }}</button>
								</div>
								<div v-if="!doc.steps.length && form.kind !== 'step'" class="nc-pe__panel text-muted">{{ __("No steps yet. Use Add step to create the first one.") }}</div>
								<template v-for="(st, i) in doc.steps" :key="st.step_id">
									<div v-if="i === 0 || doc.steps[i - 1].phase !== st.phase" class="nc-pe__over nc-pe__phase">{{ __(st.phase) }}</div>
									<StepForm v-if="form.kind === 'step' && form.row && form.row.step_id === st.step_id" :form="form" :phases="phases" :busy="busy" @save="submitStep" @cancel="closeForm" />
									<article
										v-else
										class="nc-pe__card"
										:class="{ 'nc-pe__card--sel': isSelected('step', st.step_id), 'nc-pe__card--ai': st.ai_suggested, 'nc-pe__card--over': dragOver === i }"
										:data-ai="st.ai_suggested ? '1' : null"
										:data-step-card="st.step_id"
										@dragover="onDragOver($event, i)"
										@drop.prevent="onDrop(i)"
									>
										<span class="nc-pe__drag" draggable="true" aria-hidden="true" :title="__('Drag to reorder')" @dragstart="onDragStart($event, i)" @dragend="onDragEnd">⠿</span>
										<div class="nc-pe__cardbody">
											<div class="nc-pe__meta">
												<span v-if="st.ai_suggested" class="nc-pe__pill nc-pe__pill--purple">{{ __("Suggested") }}</span>
												<strong class="nc-pe__code">{{ st.step_id }}</strong>
												<span v-for="rel in allRelations('step', st.step_id)" :key="rel" class="nc-pe__pill" :class="relPill(rel)">{{ __(rel) }}</span>
												<span v-if="badge('step', st.step_id)" class="nc-pe__pill nc-pe__pill--orange">{{ __("{0} comment(s)", [badge("step", st.step_id)]) }}</span>
											</div>
											<h4 class="nc-pe__steptitle">
												<button type="button" class="nc-pe__link" :aria-expanded="isSelected('step', st.step_id) ? 'true' : 'false'" @click="toggleStep(st.step_id)">{{ st.step_title }}</button>
											</h4>
											<p class="nc-pe__desc">{{ st.description || __("No description yet.") }}<template v-if="!isSelected('step', st.step_id) && resourcesOf(st.step_id).length"> {{ __("{0} resource(s).", [resourcesOf(st.step_id).length]) }}</template></p>

											<template v-if="isSelected('step', st.step_id)">
												<div v-if="resourcesOf(st.step_id).length" class="nc-pe__scroll">
													<table class="nc-pe__table">
														<thead><tr><th scope="col">{{ __("Type") }}</th><th scope="col">{{ __("Resource") }}</th><th scope="col">{{ __("Quantity") }}</th><th scope="col">{{ __("Unit") }}</th><th scope="col">{{ __("Headcount") }}</th><th scope="col"><span class="sr-only">{{ __("Actions") }}</span></th></tr></thead>
														<tbody>
															<tr v-for="r in resourcesOf(st.step_id)" :key="r.resource_row_id" :class="{ 'nc-pe__row--ai': r.ai_suggested }">
																<td class="nc-pe__dim">{{ __(r.resource_type) }}</td>
																<th scope="row">{{ r.resource_text }}<span class="nc-pe__small">{{ r.resource_row_id }}<template v-if="r.linked_name"> · {{ r.linked_name }}</template></span><span v-if="r.ai_suggested" class="nc-pe__pill nc-pe__pill--purple">{{ __("Suggested") }}</span></th>
																<td class="nc-num">{{ r.quantity }}</td>
																<td>{{ r.uom }}</td>
																<td class="nc-num">{{ r.headcount || "" }}</td>
																<td class="nc-pe__rowacts">
																	<button v-if="r.ai_suggested" type="button" class="nc-pe__textbtn" :disabled="busy" :aria-label="__('Accept') + ' ' + r.resource_row_id" @click="acceptResource(r)">{{ __("Accept") }}</button>
																	<button type="button" class="nc-pe__textbtn" :aria-label="__('Edit') + ' ' + r.resource_row_id" @click="openForm('resource', r)">{{ __("Edit") }}</button>
																	<button type="button" class="nc-pe__textbtn nc-pe__textbtn--danger" :disabled="busy" :aria-label="(r.ai_suggested ? __('Remove') : __('Delete')) + ' ' + r.resource_row_id" @click="r.ai_suggested ? rejectResource(r) : deleteResource(r)">{{ r.ai_suggested ? __("Remove") : __("Delete") }}</button>
																</td>
															</tr>
														</tbody>
													</table>
												</div>
												<form v-if="form.kind === 'resource' && form.step_id === st.step_id" class="nc-pe__form nc-pe__form--in" data-form @submit.prevent="submitResource" @keydown.esc="closeForm">
													<div class="nc-pe__fields">
														<label class="nc-pe__field"><span>{{ __("Type") }}</span><select v-model="form.resource_type" class="form-control" :disabled="!!form.row" @change="onType"><option v-for="t in types" :key="t" :value="t">{{ __(t) }}</option></select></label>
														<label class="nc-pe__field nc-pe__field--wide"><span>{{ __("Name") }}</span><input v-model="form.resource_text" class="form-control" list="nc-pe-suggest" required @input="suggest" /></label>
														<label class="nc-pe__field"><span>{{ isLabor ? __("Minutes per person") : __("Quantity") }}</span><input v-model.number="form.quantity" type="number" min="0" step="any" class="form-control" required /></label>
														<label class="nc-pe__field"><span>{{ __("Unit") }}</span><input v-model="form.uom" class="form-control" :readonly="isLabor" required /></label>
														<label v-if="isLabor" class="nc-pe__field"><span>{{ __("Headcount") }}</span><input v-model.number="form.headcount" type="number" min="1" class="form-control" /></label>
													</div>
													<datalist id="nc-pe-suggest"><option v-for="s in suggestions" :key="s.name" :value="s.label">{{ s.name }}</option></datalist>
													<div class="nc-pe__row">
														<button type="submit" class="btn btn-primary" :disabled="busy">{{ __("Save") }}</button>
														<button type="button" class="btn btn-default" @click="closeForm">{{ __("Cancel") }}</button>
													</div>
												</form>
												<div v-for="c in deviationsOf(st.step_id)" :key="c.name" class="nc-pe__field">
													<label :for="'nc-pe-r-' + c.name">{{ __("Reason for deviation") }}</label>
													<textarea :id="'nc-pe-r-' + c.name" v-model="reasons[c.name]" class="form-control" rows="2"></textarea>
													<div v-if="(reasons[c.name] || '') !== (c.deviation_reason || '')"><button type="button" class="btn btn-default" :disabled="busy" @click="patchCitation(c, { deviation_reason: reasons[c.name] })">{{ __("Save reason") }}</button></div>
												</div>
											</template>

											<div v-if="st.ai_suggested" class="nc-pe__row">
												<button type="button" class="btn btn-primary" :disabled="busy" :aria-label="__('Accept') + ' ' + st.step_id" @click="acceptStep(st)">{{ __("Accept") }}</button>
												<button type="button" class="btn btn-default" :disabled="busy" :aria-label="__('Remove') + ' ' + st.step_id" @click="rejectStep(st)">{{ __("Remove") }}</button>
											</div>
											<div class="nc-pe__acts">
												<button v-if="form.kind !== 'resource' || form.step_id !== st.step_id" type="button" class="nc-pe__textbtn" @click="openForm('resource', null, st.step_id)">{{ __("Add resource") }}</button>
												<button type="button" class="nc-pe__textbtn" :aria-label="__('Edit') + ' ' + st.step_id" @click="openForm('step', st)">{{ __("Edit") }}</button>
												<button v-if="!st.ai_suggested" type="button" class="nc-pe__textbtn nc-pe__textbtn--danger" :disabled="busy" :aria-label="__('Delete') + ' ' + st.step_id" @click="deleteStep(st)">{{ __("Delete") }}</button>
												<span class="nc-pe__moves">
													<button type="button" class="nc-pe__textbtn" :disabled="i === 0 || busy" :aria-label="__('Move step up') + ' ' + st.step_id" :data-move="st.step_id + ':up'" @click="move(i, -1, $event)">{{ __("Up") }}</button>
													<button type="button" class="nc-pe__textbtn" :disabled="i === doc.steps.length - 1 || busy" :aria-label="__('Move step down') + ' ' + st.step_id" :data-move="st.step_id + ':down'" @click="move(i, 1, $event)">{{ __("Down") }}</button>
												</span>
											</div>
										</div>
									</article>
								</template>
								<StepForm v-if="form.kind === 'step' && !form.row" :form="form" :phases="phases" :busy="busy" @save="submitStep" @cancel="closeForm" />
							</template>
						</section>

						<aside class="nc-pe__side" :aria-label="__('Citations')">
							<section class="nc-pe__panel">
								<div>
									<div class="nc-pe__over">{{ __("Citations") }}</div>
									<h3 class="nc-pe__h3">{{ selectionLabel || __("Select a section or step") }}</h3>
								</div>
								<p v-if="selection.key && !citations.length" class="nc-pe__sub">{{ __("No citations for this selection.") }}</p>
								<div v-for="c in citations" :key="c.name" class="nc-pe__cite">
									<div v-if="c.section_label || c.legal_document" class="nc-pe__legal">{{ c.section_label || c.legal_document }}</div>
									<blockquote v-if="c.quote" class="nc-pe__quote">{{ c.quote }}</blockquote>
									<div class="nc-pe__rels" role="group" :aria-label="__('Relation to the guideline')">
										<div class="nc-pe__label">{{ __("Relation to the guideline") }}</div>
										<button v-for="r in relations" :key="r" type="button" class="nc-pe__rel" :aria-pressed="c.relation === r ? 'true' : 'false'" :disabled="busy" @click="c.relation !== r && patchCitation(c, { relation: r })">{{ __(r) }}</button>
									</div>
									<div v-if="c.relation === deviation && selection.type === 'section'" class="nc-pe__field">
										<label :for="'nc-pe-s-' + c.name">{{ __("Reason for deviation") }}</label>
										<textarea :id="'nc-pe-s-' + c.name" v-model="reasons[c.name]" class="form-control" rows="2"></textarea>
										<div v-if="(reasons[c.name] || '') !== (c.deviation_reason || '')"><button type="button" class="btn btn-default" :disabled="busy" @click="patchCitation(c, { deviation_reason: reasons[c.name] })">{{ __("Save reason") }}</button></div>
									</div>
									<div class="nc-pe__acts">
										<button v-if="c.section_label" type="button" class="nc-pe__textbtn" @click="openSource(c.legal_section)">{{ __("Open source") }}</button>
										<button type="button" class="nc-pe__textbtn" @click="openForm('citation', c)">{{ __("Edit") }}</button>
										<button type="button" class="nc-pe__textbtn nc-pe__textbtn--danger" :disabled="busy" @click="deleteCitation(c)">{{ __("Delete") }}</button>
									</div>
								</div>
								<form v-if="form.kind === 'citation'" class="nc-pe__form nc-pe__form--in" data-form @submit.prevent="submitCitation" @keydown.esc="closeForm">
									<label class="nc-pe__field"><span>{{ __("Relation") }}</span><select v-model="form.relation" class="form-control"><option v-for="r in relations" :key="r" :value="r">{{ __(r) }}</option></select></label>
									<label class="nc-pe__field"><span>{{ __("Legal document") }}</span><select v-model="form.legal_document" class="form-control" @change="onLegalDocumentChange"><option value=""></option><option v-for="d in legalDocumentOptions" :key="d.name" :value="d.name">{{ d.doc_number }} — {{ d.title }}</option></select></label>
									<label class="nc-pe__field"><span>{{ __("Legal section") }}</span><select v-model="form.legal_section" class="form-control" :disabled="!form.legal_document"><option value=""></option><option v-for="x in legalSectionOptions" :key="x.name" :value="x.name">{{ x.section_no }}{{ x.heading ? " — " + x.heading : "" }}</option></select></label>
									<label class="nc-pe__field"><span>{{ __("Quote") }}</span><textarea v-model="form.quote" class="form-control" rows="3"></textarea></label>
									<label class="nc-pe__field"><span>{{ __("Reason") }}</span><textarea v-model="form.deviation_reason" class="form-control" rows="2"></textarea></label>
									<div class="nc-pe__row">
										<button type="submit" class="btn btn-primary" :disabled="busy">{{ __("Save") }}</button>
										<button type="button" class="btn btn-default" @click="closeForm">{{ __("Cancel") }}</button>
									</div>
								</form>
								<div v-else-if="selection.key"><button type="button" class="btn btn-default" @click="openForm('citation')">{{ __("Add citation") }}</button></div>
							</section>
							<section v-if="allComments.length" class="nc-pe__panel">
								<h3 class="nc-pe__h3">{{ __("Review comments") }}</h3>
								<label class="nc-pe__only"><input v-model="onlyOpen" type="checkbox" /> {{ __("Only unresolved") }}</label>
								<ReviewThread :comments="shownComments" :can-resolve="canResolve" :busy="busy" show-target @resolve="resolve" />
							</section>
						</aside>
					</div>
				</template>

				<!-- SCR-DSK-010: thẩm định, ban hành, chỉ đọc -->
				<template v-else>
					<ol v-if="levels.length" class="nc-pe__levels" :aria-label="__('Approval levels')">
						<li v-for="(l, n) in levels" :key="l.name" :class="'nc-pe__level--' + l.state">
							<span class="nc-pe__stageno" aria-hidden="true">{{ l.state === "done" ? "✓" : n + 1 }}</span>
							<div><strong>{{ l.name }}</strong><span class="nc-pe__sub">{{ l.note }}</span></div>
						</li>
					</ol>
					<div class="nc-pe__cols">
						<div class="nc-pe__main">
							<section v-if="review" :aria-label="__('Deviations summary')" class="nc-pe__stack">
								<div><h3 class="nc-pe__h2">{{ __("Look at these first") }}</h3><p class="nc-pe__sub">{{ __("Parts that differ from the guideline or have no basis.") }}</p></div>
								<p v-if="!review.deviations.length" class="nc-pe__panel">{{ __("No deviations or unsupported items.") }}</p>
								<div v-else class="nc-pe__devs">
									<article v-for="d in review.deviations" :key="d.idx" class="nc-pe__card nc-pe__card--dev">
										<div class="nc-pe__meta"><span class="nc-pe__pill" :class="relPill(d.relation)">{{ __(d.relation) }}</span><button type="button" class="nc-pe__link" @click="jump(d)">{{ targetLabel(d) }}</button></div>
										<p v-if="d.quote"><span class="nc-pe__dim">{{ __("Guideline") }}:</span> {{ d.quote }}</p>
										<p v-if="d.deviation_reason"><span class="nc-pe__dim">{{ __("Reason") }}:</span> {{ d.deviation_reason }}</p>
										<p v-else-if="d.relation === deviation" class="nc-pe__dim">{{ __("No reason given.") }}</p>
									</article>
								</div>
							</section>
							<section class="nc-pe__panel">
								<div class="nc-pe__headrow">
									<h3 class="nc-pe__h2">{{ fullText ? __("Full text") : __("Steps") }}</h3>
									<button type="button" class="nc-pe__textbtn" :aria-pressed="fullText ? 'true' : 'false'" @click="fullText = !fullText">{{ fullText ? __("Show steps only") : __("View full text of {0} sections", [doc.sections.length]) }}</button>
								</div>
								<template v-for="s in fullText ? doc.sections : doc.sections.filter((x) => x.key === 'steps')" :key="s.key">
									<div v-if="s.key !== 'steps'" class="nc-pe__readsec">
										<div class="nc-pe__meta">
											<h4 class="nc-pe__steptitle"><button type="button" class="nc-pe__link" :aria-expanded="isSelected('section', s.label) ? 'true' : 'false'" @click="toggleSection(s)">{{ __(s.title || s.label) }}</button></h4>
											<span v-for="rel in allRelations('section', s.label)" :key="rel" class="nc-pe__pill" :class="relPill(rel)">{{ __(rel) }}</span>
											<span v-if="badge('section', s.label)" class="nc-pe__navnote nc-pe__navnote--orange">{{ __("{0} comment(s)", [badge("section", s.label)]) }}</span>
										</div>
										<div v-if="plainText(s.value)" class="nc-pe__read">{{ plainText(s.value) }}</div>
										<div v-else class="nc-pe__sub">{{ __("No content yet") }}</div>
										<ReviewThread v-if="isSelected('section', s.label)" :comments="commentsOf('section', s.label)" :target="'section:' + s.label" :label="__('Comment on {0}', [__(s.title || s.label)])" :can-comment="canComment" :can-resolve="canResolve" :busy="busy" @submit="submitComment" @resolve="resolve" />
									</div>
									<template v-else>
										<h4 v-if="fullText" class="nc-pe__steptitle nc-pe__readsec">{{ __(s.title || s.label) }}</h4>
										<p v-if="!doc.steps.length" class="nc-pe__sub">{{ __("No content yet") }}</p>
										<ul class="nc-pe__steps">
											<li v-for="st in doc.steps" :key="st.step_id" :data-step-card="st.step_id">
												<button type="button" class="nc-pe__steprow" :aria-expanded="isSelected('step', st.step_id) ? 'true' : 'false'" @click="toggleStep(st.step_id)">
													<strong class="nc-pe__code">{{ st.step_id }}</strong>
													<span class="nc-pe__stepname">{{ st.step_title }}</span>
													<span v-for="rel in allRelations('step', st.step_id)" :key="rel" class="nc-pe__pill" :class="relPill(rel)">{{ __(rel) }}</span>
													<span class="nc-pe__navnote" :class="{ 'nc-pe__navnote--orange': badge('step', st.step_id) }">{{ commentsOf("step", st.step_id).length ? __("{0} comment(s)", [commentsOf("step", st.step_id).length]) : __("No comments") }}</span>
												</button>
												<div v-if="fullText || isSelected('step', st.step_id)" class="nc-pe__stepbody">
													<p class="nc-pe__desc"><span class="nc-pe__dim">{{ __(st.phase) }}.</span> {{ st.description }}</p>
													<div v-if="resourcesOf(st.step_id).length" class="nc-pe__scroll">
														<table class="nc-pe__table">
															<thead><tr><th scope="col">{{ __("Type") }}</th><th scope="col">{{ __("Resource") }}</th><th scope="col">{{ __("Quantity") }}</th><th scope="col">{{ __("Unit") }}</th><th scope="col">{{ __("Headcount") }}</th></tr></thead>
															<tbody><tr v-for="r in resourcesOf(st.step_id)" :key="r.resource_row_id"><td class="nc-pe__dim">{{ __(r.resource_type) }}</td><th scope="row">{{ r.resource_text }}<span class="nc-pe__small">{{ r.resource_row_id }}</span></th><td class="nc-num">{{ r.quantity }}</td><td>{{ r.uom }}</td><td class="nc-num">{{ r.headcount || "" }}</td></tr></tbody>
														</table>
													</div>
													<div v-for="c in citationsOf('step', st.step_id)" :key="c.name" class="nc-pe__quote">
														<strong v-if="c.section_label || c.legal_document">{{ c.section_label || c.legal_document }}</strong>
														<div v-if="c.quote">{{ c.quote }}</div>
														<button v-if="c.section_label" type="button" class="nc-pe__textbtn" @click="openSource(c.legal_section)">{{ __("Open source") }}</button>
													</div>
													<ReviewThread v-if="isSelected('step', st.step_id)" :comments="commentsOf('step', st.step_id)" :target="'step:' + st.step_id" :label="__('Comment on {0}', [st.step_id])" :can-comment="canComment" :can-resolve="canResolve" :busy="busy" @submit="submitComment" @resolve="resolve" />
												</div>
											</li>
										</ul>
									</template>
								</template>
							</section>
						</div>
						<aside class="nc-pe__side">
							<section v-if="review" class="nc-pe__panel">
								<template v-if="primaryActions.length || review.actions.includes(reject)">
									<h3 class="nc-pe__h3">{{ __("Your decision") }}</h3>
									<p v-if="review.open_comments" class="nc-pe__sub">{{ __("Open comments") }}: {{ review.open_comments }}</p>
									<button v-for="a in primaryActions" :key="a" type="button" class="btn btn-primary" :disabled="busy" @click="openAction(a)">{{ __(a) }}</button>
									<button v-if="review.actions.includes(reject)" type="button" class="btn btn-default" :disabled="busy" @click="openAction(reject)">{{ __(reject) }}</button>
									<p class="nc-pe__sub">{{ __("If rejected, the procedure returns to draft with the reason.") }}</p>
								</template>
								<template v-else-if="closed">
									<h3 class="nc-pe__h3">{{ __(doc.workflow_state) }}</h3>
									<dl class="nc-pe__facts">
										<template v-if="review.decision_no"><dt>{{ __("Decision number") }}</dt><dd>{{ review.decision_no }}</dd></template>
										<template v-if="review.effective_date"><dt>{{ __("Effective date") }}</dt><dd>{{ date(review.effective_date) }}</dd></template>
										<template v-if="review.last_withdraw && doc.workflow_state !== published"><dt>{{ __("Withdrawal reason") }}</dt><dd>{{ review.last_withdraw.reason }}</dd></template>
									</dl>
									<button v-if="canRevise" type="button" class="btn btn-default" :disabled="busy" @click="revise">{{ __("Revise") }}</button>
								</template>
								<template v-else>
									<h3 class="nc-pe__h3">{{ __(doc.workflow_state) }}</h3>
									<p class="nc-pe__sub">{{ __("No action is needed from you at this step.") }}</p>
								</template>
							</section>
							<section class="nc-pe__panel">
								<h3 class="nc-pe__h3">{{ __("Printed copy") }}</h3>
								<div class="nc-pe__row">
									<button type="button" class="btn btn-default" @click="download('download_pdf')">{{ __("Print PDF") }}</button>
									<button type="button" class="btn btn-default" @click="download('download_docx')">{{ __("Download DOCX") }}</button>
								</div>
							</section>
							<section v-if="review && (canComment || commentsOf('', '').length)" class="nc-pe__panel">
								<h3 class="nc-pe__h3">{{ __("General comment") }}</h3>
								<ReviewThread :comments="commentsOf('', '')" target="" :label="__('General comment')" :can-comment="canComment" :can-resolve="canResolve" :busy="busy" @submit="submitComment" @resolve="resolve" />
							</section>
						</aside>
					</div>
				</template>
			</template>
		</div>
	</div>
</template>

<script>
const API = "normcore.api.procedure.";
const WF = "normcore.api.procedure_workflow.";
const PRIMARY = ["Gửi duyệt", "Đồng ý", "Thông qua", "Ban hành"];
const CLOSED = ["Đã ban hành", "Đã thay thế", "Đã thu hồi"];
// Màu chỉ báo theo design.md mục 3
const STATE_COLOR = { "Nháp": "gray", "Chờ trưởng khoa duyệt": "orange", "Chờ hội đồng thẩm định": "orange", "Chờ ban hành": "orange", "Đã ban hành": "green", "Đã thay thế": "darkgrey", "Đã thu hồi": "red" };
const NEXT_LABEL = { "Gửi duyệt": "Chờ trưởng khoa duyệt", "Đồng ý": "Chờ hội đồng thẩm định", "Thông qua": "Chờ ban hành" };

// Các dòng lỗi của máy chủ (frappe.throw nối bằng <br>), mỗi lỗi một dòng.
function linesFromError(r) {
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

// Lấy nội dung lỗi của máy chủ (frappe.throw → _server_messages) thành chữ thuần để hiện ở dải lỗi.
function messageFromError(r) {
	if (!r || !r._server_messages) return "";
	try {
		return JSON.parse(r._server_messages)
			.map((m) => (typeof m === "string" && m.startsWith("{") ? JSON.parse(m).message : m))
			.map((m) => String(m).replace(/<[^>]*>/g, "").trim())
			.filter(Boolean)
			.join(" ");
	} catch (e) {
		return "";
	}
}
// FEAT-025 (FR-AI-006): nhóm kết quả kiểm tra nhất quán bằng quy tắc, theo thứ tự hiển thị
const RULE_GROUPS = [
	{ kind: "missing_in_preparation", title: "Resources used in steps but missing from preparation" },
	{ kind: "unused_in_steps", title: "Prepared resources not used in any step" },
	{ kind: "no_performer", title: "Steps without performer" },
];
export default {
	name: "ProcedureEditor",
	props: { initialName: { type: String, default: "" } },
	emits: ["loaded"],
	data() {
		return {
			procedures: [],
			selected: this.initialName,
			doc: null,
			drafts: {},
			saved: {}, // văn bản các phần theo máy chủ, để biết phần nào chưa lưu
			savedAt: "",
			names: { service: "", department: "" }, // tên hiển thị, do procedure_editor.bundle.js nạp
			activeKey: "steps",
			view: "edit", // "edit" | "check" (kiểm tra và gửi duyệt)
			fullText: false,
			reasons: {},
			dragFrom: -1,
			dragOver: -1,
			legalDocuments: [],
			legalSections: [],
			selection: { type: "", key: "" },
			error: "",
			existing: "",
			busy: false,
			showRequest: false,
			loading: false,
			published: "Đã ban hành",
			laborUom: "phút",
			phases: ["Chuẩn bị", "Thực hiện", "Theo dõi", "Kết thúc"],
			types: ["Nhân lực", "Thuốc", "Hóa chất", "Dịch truyền", "Vật tư", "Thiết bị", "Phòng", "Khác"],
			relations: ["Theo hướng dẫn", "Khác biệt", "Chưa có căn cứ"],
			suggestions: [],
			form: { kind: "" },
			review: null,
			reviewError: "",
			draft: "Nháp",
			submitAction: "Gửi duyệt",
			deviation: "Khác biệt",
			reject: "Từ chối",
			withdrawAction: "Thu hồi",
			compare: null,
			onlyOpen: false,
			consistency: null,
			consistencyStale: false,
			checking: false,
			showPicker: false,
			};
	},
	computed: {
		ruleGroups() {
			const items = (this.consistency && this.consistency.rule_issues) || [];
			return RULE_GROUPS.map((g) => ({ ...g, items: items.filter((i) => i.kind === g.kind) })).filter((g) => g.items.length);
		},
		noPrepStep() {
			return ((this.consistency && this.consistency.rule_issues) || []).find((i) => i.kind === "no_preparation_step");
		},
		aiIssues() {
			const ai = this.consistency && this.consistency.ai;
			return ai && ai.status === "done" ? ai.issues || [] : null;
		},
		// giữ giá trị đang chọn trong danh sách kể cả khi người dùng không có quyền đọc thư viện văn bản
		legalDocumentOptions() {
			const cur = this.form.legal_document;
			return cur && !this.legalDocuments.some((d) => d.name === cur) ? [{ name: cur, doc_number: cur, title: "" }, ...this.legalDocuments] : this.legalDocuments;
		},
		legalSectionOptions() {
			const cur = this.form.legal_section;
			return cur && !this.legalSections.some((x) => x.name === cur) ? [{ name: cur, section_no: cur, heading: "" }, ...this.legalSections] : this.legalSections;
		},
		canCreate() {
			// G1: NC Auditor không thấy nút tạo/sao chép (máy chủ vẫn từ chối)
			return frappe.model.can_create("NC Clinical Procedure");
		},
		isLabor() {
			return this.form.resource_type === "Nhân lực";
		},
		canRevise() {
			return !!this.doc && this.doc.workflow_state === this.published && frappe.model.can_create("NC Clinical Procedure") && frappe.model.can_write("NC Clinical Procedure");
		},
		pendingAi() {
			if (!this.doc) return 0;
			return this.doc.steps.filter((s) => s.ai_suggested).length + this.doc.resources.filter((r) => r.ai_suggested).length;
		},
		closed() {
			return !!this.doc && CLOSED.includes(this.doc.workflow_state);
		},
		primaryActions() {
			return PRIMARY.filter((a) => this.review && this.review.actions.includes(a));
		},
		editing() {
			return !!this.doc && !!this.doc.can_edit;
		},
		canSubmit() {
			return this.editing && this.primaryActions.includes(this.submitAction);
		},
		activeSection() {
			const rows = (this.doc && this.doc.sections) || [];
			return rows.find((s) => s.key === this.activeKey) || rows.find((s) => s.key === "steps") || rows[0];
		},
		// Trích dẫn của phần hoặc bước đang chọn; get_procedure đã trả đủ mọi trích dẫn
		citations() {
			return this.selection.key ? this.citationsOf(this.selection.type, this.selection.key) : [];
		},
		selectionLabel() {
			const { type, key } = this.selection;
			if (!key) return "";
			return this.targetLabel(type === "step" ? { target_step_id: key } : { target_section: key });
		},
		deviationCount() {
			return this.doc.citations.filter((c) => c.relation === this.deviation).length;
		},
		noBasisCount() {
			return this.doc.citations.filter((c) => c.relation === "Chưa có căn cứ").length;
		},
		// 1 Yêu cầu, 2 Soạn, 3 Kiểm tra, 4 Duyệt, 5 Ban hành; 6 = xong cả; 0 = ngoài luồng (đã thay thế, đã thu hồi)
		stage() {
			const state = this.doc.workflow_state;
			if (state === this.draft) return this.view === "check" ? 3 : 2;
			if (state === "Chờ ban hành") return 5;
			if (state === this.published) return 6;
			return CLOSED.includes(state) ? 0 : 4;
		},
		stages() {
			return [__("Request step"), __("Drafting step"), __("Check"), __("Approval"), __("Issue", null, "Procedure Editor")].map((label, i) => ({
				no: i + 1,
				label,
				state: i + 1 < this.stage ? "done" : i + 1 === this.stage ? "current" : "todo",
			}));
		},
		// Suy từ trạng thái, không ghi ngày vì get_review không trả ngày của từng cấp
		levels() {
			const at = { "Chờ trưởng khoa duyệt": 1, "Chờ hội đồng thẩm định": 2, "Chờ ban hành": 3, "Đã ban hành": 4 }[this.doc.workflow_state];
			if (!at) return [];
			return [
				[__("Author"), __("Submitted")],
				[__("Department head"), __("Agreed")],
				[__("Professional council"), __("Passed by council")],
				[__("Director"), __("Issued", null, "Procedure Editor")],
			].map(([name, done], i) => ({ name, state: i < at ? "done" : i === at ? "current" : "todo", note: i < at ? done : i === at ? __("In review") : __("Not their turn yet") }));
		},
		// Cùng điều kiện với normcore/procedure/validation.py submit_errors; máy chủ vẫn kiểm lại khi gửi
		blockers() {
			const d = this.doc;
			const out = [];
			const step = (key) => ({ type: "step", key });
			d.sections.filter((s) => this.isDirty(s.key)).forEach((s) => out.push({ text: __("Section {0} has unsaved text", [__(s.title || s.label)]), target: { type: "section", key: s.label } }));
			d.sections.filter((s) => s.key !== "steps" && !this.isDirty(s.key) && !this.plainText(s.value).trim()).forEach((s) => out.push({ text: __("Section {0} is empty; if not applicable, write: Không có", [__(s.title || s.label)]), target: { type: "section", key: s.label } }));
			if (!d.steps.some((s) => s.phase === "Thực hiện")) out.push({ text: __("No step in the performing phase yet") });
			d.steps.forEach((s) => {
				if (!String(s.description || "").trim()) out.push({ text: __("Step {0} has no description", [s.step_id]), target: step(s.step_id) });
				if (s.ai_suggested) out.push({ text: __("Step {0} is still an AI suggestion", [s.step_id]), target: step(s.step_id) });
			});
			d.resources.forEach((r) => {
				const at = [r.resource_text, r.step_id];
				if (!(r.quantity > 0)) out.push({ text: __("Resource {0} in step {1} has no quantity", at), target: step(r.step_id) });
				if (!String(r.uom || "").trim()) out.push({ text: __("Resource {0} in step {1} has no unit", at), target: step(r.step_id) });
				if (r.ai_suggested) out.push({ text: __("Resource {0} in step {1} is still an AI suggestion", at), target: step(r.step_id) });
			});
			d.citations.forEach((c) => {
				if (c.relation === this.deviation && !String(c.deviation_reason || "").trim()) out.push({ text: __("{0}: deviation without a reason", [this.targetLabel(c)]), target: this.targetOf(c) });
			});
			return out;
		},
		warnings() {
			const d = this.doc;
			const out = d.citations.filter((c) => c.relation === "Chưa có căn cứ").map((c) => ({ text: __("{0} is marked as unsupported", [this.targetLabel(c)]), target: this.targetOf(c) }));
			const targets = [
				...d.sections.filter((s) => s.key !== "steps" && s.key !== "references" && this.plainText(s.value) && !/^không có\.?$/i.test(this.plainText(s.value).trim())).map((s) => ({ type: "section", key: s.label })),
				...d.steps.map((s) => ({ type: "step", key: s.step_id })),
			];
			const uncited = targets.filter((t) => !this.citationsOf(t.type, t.key).length);
			if (uncited.length) {
				const names = uncited.map((t) => (t.type === "step" ? t.key : this.targetLabel({ target_section: t.key })));
				out.push({ text: __("No citation yet: {0}", [names.join(", ")]), target: uncited[0] });
			}
			if (this.review && this.review.open_comments) out.push({ text: __("{0} review comment(s) not yet resolved", [this.review.open_comments]) });
			return out;
		},
		passed() {
			const d = this.doc;
			return [
				[d.sections.every((s) => s.key === "steps" || this.plainText(s.value).trim()), __("All 7 required sections are filled in.")],
				[d.steps.some((s) => s.phase === "Thực hiện"), __("There is at least one step in the performing phase.")],
				[d.steps.length && d.steps.every((s) => String(s.description || "").trim()), __("Every step has a description.")],
				[d.resources.length && d.resources.every((r) => r.quantity > 0 && String(r.uom || "").trim()), __("Every resource has a quantity and a unit.")],
				[this.deviationCount && d.citations.every((c) => c.relation !== this.deviation || String(c.deviation_reason || "").trim()), __("Every deviation has a reason.")],
				[d.ai_log && !this.pendingAi, __("All AI suggestions are handled.")],
			]
				.filter(([ok]) => ok)
				.map(([, text]) => text);
		},
		allComments() {
			const r = this.review;
			if (!r) return [];
			const rows = [...r.comments_general, ...Object.values(r.comments_by_section).flat(), ...Object.values(r.comments_by_step).flat()];
			return rows.sort((a, b) => String(a.creation).localeCompare(String(b.creation)));
		},
		shownComments() {
			const sel = this.selection;
			let rows = this.allComments;
			if (sel.key) rows = rows.filter((c) => (sel.type === "step" ? c.target_step_id === sel.key : c.target_section === sel.key));
			return this.onlyOpen ? rows.filter((c) => !c.resolved) : rows;
		},
		canResolve() {
			return !!this.review && frappe.model.can_write("NC Review Comment");
		},
		canComment() {
			// Ghi ý kiến chỉ ở trạng thái chờ duyệt, người có quyền tạo NC Review Comment (Auditor không)
			return !!this.review && !this.closed && this.doc.workflow_state !== this.draft && frappe.model.can_create("NC Review Comment");
		},
	},
	mounted() {
		this.refreshList();
		if (this.selected) this.load(this.selected);
		if (typeof document !== "undefined") document.addEventListener("pointerdown", this.onOutside);
	},
	beforeUnmount() {
		document.removeEventListener("pointerdown", this.onOutside);
	},
	methods: {
		// Bản 1.2: nội dung phần có thể được lưu kèm thẻ HTML; ở chế độ chỉ đọc hiện chữ thường, giữ xuống dòng
		plainText(v) {
			return String(v || "")
				.replace(/<\s*br\s*\/?>/gi, "\n")
				.replace(/<\/(p|div|li|h[1-6])\s*>/gi, "\n")
				.replace(/<[^>]*>/g, "")
				.replace(/&nbsp;/g, " ")
				.replace(/&amp;/g, "&")
				.replace(/&lt;/g, "<")
				.replace(/&gt;/g, ">")
				.replace(/\n{3,}/g, "\n\n")
				.trim();
		},
		closeMenu() {
			const menu = (this.$refs || {}).menu;
			if (menu) menu.open = false;
		},
		// Bấm ra ngoài menu "Thao tác khác" thì đóng (NORM-115 G28)
		onOutside(e) {
			const menu = this.$refs.menu;
			if (menu && menu.open && !menu.contains(e.target)) this.closeMenu();
		},
		// Một đường tạo quy trình duy nhất, dùng chung với danh sách (NORM-115 G29)
		startNew() {
			frappe.require("/assets/normcore/js/ai_draft_dialog.js", () => normcore.procedure.start_new());
		},
		pickCopy() {
			frappe.prompt(
				[
					{ fieldname: "service", fieldtype: "Link", options: "NC Technical Service", label: __("Technical service"), reqd: 1, only_select: 1 },
					{ fieldname: "department", fieldtype: "Link", options: "NC Department", label: __("Department"), reqd: 1, only_select: 1 },
				],
				({ service, department }) => {
					this.form = { kind: "copy", service, department };
					this.submitProcedureForm();
				},
				__("Copy from this procedure"),
				__("Copy")
			);
		},
		loadLegalDocuments() {
			return this.call("list_legal_documents").then((r) => (this.legalDocuments = r || [])).catch(() => (this.legalDocuments = []));
		},
		loadLegalSections(document) {
			if (!document) return (this.legalSections = []);
			return this.call("list_legal_sections", { legal_document: document }).then((r) => (this.legalSections = r || [])).catch(() => (this.legalSections = []));
		},
		onLegalDocumentChange() {
			this.form.legal_section = "";
			return this.loadLegalSections(this.form.legal_document);
		},
		call(method, args) {
			this.error = "";
			this.existing = "";
			// silent: không để Desk mở hộp thoại "Tin nhắn"; lỗi hiện ở dải role="alert" (ui-design.md, E15)
			let serverMessage = "";
			// frappe.call trả về jQuery Deferred (không có .finally): bọc thành Promise chuẩn để mọi chỗ gọi dùng được .finally
			return Promise.resolve(
				frappe.call({
					method: API + method,
					args,
					freeze: false,
					silent: true,
					error(r) {
						serverMessage = messageFromError(r);
					},
				})
			)
				.then((r) => r.message)
				.catch((e) => {
					this.error = serverMessage || messageFromError(e && e.responseJSON) || __("Could not complete the request. See the message from the server.");
					throw e;
				});
		},
		refreshList() {
			return this.call("list_procedures").then((r) => (this.procedures = r || [])).catch(() => {});
		},
		resourcesOf(stepId) {
			return this.doc.resources.filter((r) => r.step_id === stepId);
		},
		relationsOf(type, key) {
			// "Theo hướng dẫn" không hiện ở đầu thẻ (đỡ nhiễu); chỉ Khác biệt, Chưa có căn cứ (FEAT-024)
			const rels = (this.doc.relations || {})[type + ":" + key] || [];
			return rels.filter((r) => r !== "Theo hướng dẫn");
		},
		allRelations(type, key) {
			return (this.doc.relations || {})[type + ":" + key] || [];
		},
		citationsOf(type, key) {
			return (this.doc.citations || []).filter((c) => (type === "step" ? c.target_step_id === key : !c.target_step_id && c.target_section === key));
		},
		deviationsOf(stepId) {
			return this.citationsOf("step", stepId).filter((c) => c.relation === this.deviation);
		},
		commentsOf(type, key) {
			return this.allComments.filter((c) => (type === "step" ? c.target_step_id === key : type === "section" ? !c.target_step_id && c.target_section === key : !c.target_step_id && !c.target_section));
		},
		targetOf(c) {
			return c.target_step_id ? { type: "step", key: c.target_step_id } : { type: "section", key: c.target_section };
		},
		targetLabel(c) {
			if (c.target_step_id) {
				const st = this.doc.steps.find((s) => s.step_id === c.target_step_id);
				return c.target_step_id + (st ? " · " + st.step_title : "");
			}
			const sec = this.doc.sections.find((s) => s.label === c.target_section);
			return __((sec && (sec.title || sec.label)) || c.target_section || "");
		},
		isDirty(key) {
			return key !== "steps" && (this.drafts[key] || "") !== (this.saved[key] || "");
		},
		userName(user) {
			return (frappe.user && frappe.user.full_name && frappe.user.full_name(user)) || user;
		},
		date(value) {
			return value ? frappe.datetime.str_to_user(value) : "";
		},
		dateTime(value) {
			return this.date(String(value || "").split(".")[0]);
		},
		acceptSuggestions(args) {
			return this.run(() => this.call("accept_suggestions", { procedure: this.doc.name, ...args }).then(() => this.reload()));
		},
		acceptStep(st) {
			return this.acceptSuggestions({ step_ids: [st.step_id] });
		},
		acceptResource(r) {
			return this.acceptSuggestions({ resource_row_ids: [r.resource_row_id] });
		},
		acceptAll() {
			frappe.confirm(__("Accept all {0} AI suggestions?", [this.pendingAi]), () => this.acceptSuggestions({ all: 1 }));
		},
		rejectStep(st) {
			frappe.confirm(__("Remove suggested step {0} with its resources and citations?", [st.step_id]), () =>
				this.run(() => this.call("reject_suggestion", { procedure: this.doc.name, step_id: st.step_id }).then(() => this.reload()))
			);
		},
		rejectResource(r) {
			frappe.confirm(__("Remove suggested resource {0}?", [r.resource_row_id]), () =>
				this.run(() => this.call("delete_resource", { procedure: this.doc.name, resource_row_id: r.resource_row_id }).then(() => this.reload()))
			);
		},
		nextSuggestion() {
			const el = this.$el.querySelector(".nc-pe__card--ai");
			if (el) {
				el.scrollIntoView({ block: "nearest" });
				const btn = el.querySelector("button");
				if (btn) btn.focus();
			}
		},
		openSource(section) {
			return Promise.resolve(frappe.call({ method: "normcore.api.library.get_source_view", args: { section } })).then((r) => {
				const v = r.message || {};
				const html = "<pre style=\"white-space:pre-wrap\">" + frappe.utils.escape_html(v.plain_text || v.text || "") + "</pre>";
				new frappe.ui.Dialog({ title: __("Open source"), fields: [{ fieldtype: "HTML", fieldname: "src", options: html }] }).show();
			});
		},
		relClass(rel) {
			return { "Theo hướng dẫn": "nc-pe__navnote--green", "Khác biệt": "nc-pe__navnote--orange", "Chưa có căn cứ": "nc-pe__navnote--red" }[rel];
		},
		relPill(rel) {
			return { "Theo hướng dẫn": "nc-pe__pill--green", "Khác biệt": "nc-pe__pill--orange", "Chưa có căn cứ": "nc-pe__pill--red" }[rel];
		},
		isSelected(type, key) {
			return this.selection.type === type && this.selection.key === key;
		},
		select(type, key) {
			if (this.form.kind === "citation" || this.form.kind === "resource") this.closeForm(); // biểu mẫu gắn với mục cũ
			this.selection = { type, key };
			if (type === "step") this.activeKey = "steps";
			else {
				const sec = this.doc.sections.find((s) => s.label === key);
				if (sec) this.activeKey = sec.key;
			}
		},
		openSection(s) {
			this.activeKey = s.key;
			if (s.key !== "steps" || this.selection.type !== "step") this.select("section", s.label);
		},
		toggleStep(stepId) {
			if (this.isSelected("step", stepId)) this.selection = { type: "", key: "" };
			else this.select("step", stepId);
		},
		toggleSection(s) {
			if (this.isSelected("section", s.label)) this.selection = { type: "", key: "" };
			else this.select("section", s.label);
		},
		goTarget(target) {
			if (target.type === "step") this.goStep(target.key);
			else {
				this.view = "edit";
				this.select("section", target.key);
			}
		},
		openCheck() {
			this.closeForm();
			this.view = "check";
		},
		closeCheck() {
			this.view = "edit";
		},
		openService() {
			frappe.set_route("Form", "NC Technical Service", this.doc.technical_service);
		},
		openHistory() {
			frappe.set_route("Form", "NC Clinical Procedure", this.doc.name);
		},
		patchCitation(c, change) {
			const body = { relation: c.relation, legal_document: c.legal_document || "", legal_section: c.legal_section || "", quote: c.quote || "", deviation_reason: this.reasons[c.name] || "", ...change };
			return this.run(() => this.call("update_citation", { procedure: this.doc.name, citation: c.name, ...body }).then(() => this.reload()));
		},
		// Kéo thả: phần thêm cho chuột, nút Lên/Xuống vẫn là đường chính cho bàn phím (AMD-005)
		onDragStart(ev, i) {
			this.dragFrom = i;
			ev.dataTransfer.effectAllowed = "move";
			ev.dataTransfer.setData("text/plain", String(i));
		},
		onDragOver(ev, i) {
			if (this.dragFrom < 0 || this.busy) return;
			ev.preventDefault();
			this.dragOver = i;
		},
		onDragEnd() {
			this.dragFrom = -1;
			this.dragOver = -1;
		},
		onDrop(i) {
			const from = this.dragFrom;
			this.onDragEnd();
			if (from < 0 || from === i || this.busy) return;
			const order = this.doc.steps.map((s) => s.step_id);
			order.splice(i, 0, order.splice(from, 1)[0]);
			return this.run(() => this.call("reorder_steps", { procedure: this.doc.name, order }).then(() => this.reload()));
		},
		load(name) {
			this.closeForm();
			this.closeMenu();
			const same = !!this.doc && this.doc.name === name;
			if (!same) {
				this.closeConsistency();
				this.view = "edit";
				this.activeKey = "steps";
				this.selection = { type: "", key: "" };
				this.fullText = false;
				this.savedAt = "";
				this.names = { service: "", department: "" };
			}
			if (!name) {
				this.doc = null;
				return Promise.resolve();
			}
			this.selected = name;
			this.loading = true;
			return this.call("get_procedure", { name })
				.then((doc) => {
					const before = (same && this.doc.citations) || [];
					const typed = Object.fromEntries(before.filter((c) => (this.reasons[c.name] || "") !== (c.deviation_reason || "")).map((c) => [c.name, this.reasons[c.name]]));
					this.doc = doc;
					// ô nhập chữ: bản nháp cũ lưu HTML (<p>…</p>) thì hiện chữ thuần, lưu lại cũng là chữ thuần
					const fresh = Object.fromEntries(doc.sections.filter((s) => s.key !== "steps").map((s) => [s.key, this.plainText(s.value)]));
					// tải lại cùng quy trình: giữ chữ đang gõ dở ở các phần chưa lưu
					const kept = same ? Object.fromEntries(Object.keys(fresh).filter((k) => this.isDirty(k)).map((k) => [k, this.drafts[k]])) : {};
					this.saved = fresh;
					this.drafts = { ...fresh, ...kept };
					this.reasons = Object.fromEntries((doc.citations || []).map((c) => [c.name, c.name in typed ? typed[c.name] : c.deviation_reason || ""]));
					if (this.view === "check" && !doc.can_edit) this.view = "edit";
					return this.loadReview();
				})
				.then(() => {
					this.showPicker = false;
					if (this.doc && this.$emit) this.$emit("loaded", { doc: this.doc, review: this.review, primary: this.primaryActions });
				})
				.catch(() => {})
				.finally(() => (this.loading = false));
		},
		// --- sửa đổi, so sánh, thu hồi (FEAT-008) ---
		show(name, target) {
			this.compare = target ? { base: name, target } : null;
			return target ? Promise.resolve() : this.load(name);
		},
		routeCompare(base, target) {
			frappe.set_route("procedure-editor", base, "compare", target);
		},
		closeCompare(name) {
			this.compare = null;
			frappe.set_route("procedure-editor", name);
		},
		openCompare() {
			frappe.set_route("procedure-editor", this.doc.previous_version || this.doc.name, "compare", this.doc.name);
		},
		revise() {
			frappe.confirm(__("Create a draft of the next version from version {0}. Step codes are kept; the draft goes through the approval flow like the first version.", [this.doc.version_no]), () =>
				this.run(() =>
					this.call("create_revision", { procedure: this.doc.name }).then((r) => {
						if (r.existing) frappe.show_alert({ message: __("A draft already exists: {0}", [r.name]), indicator: "orange" });
						return this.load(r.name);
					})
				)
			);
		},
		withdraw() {
			const dialog = new frappe.ui.Dialog({
				title: __("Withdraw"),
				fields: [
					{ fieldname: "reason", fieldtype: "Small Text", label: __("Withdrawal reason"), reqd: 1 },
					{ fieldname: "note", fieldtype: "HTML", options: "<p>" + frappe.utils.escape_html(__("After withdrawing, the procedure moves to Withdrawn and can no longer be used as a basis.")) + "</p>" },
					{ fieldname: "errors", fieldtype: "HTML" },
				],
				primary_action_label: __("Withdraw"),
				primary_action: (values) => {
					if (!(values.reason || "").trim()) {
						dialog.fields_dict.errors.$wrapper.html('<div role="alert">' + frappe.utils.escape_html(__("Withdrawal reason is required")) + "</div>");
						return;
					}
					this.callWf("apply_action", { procedure: this.doc.name, action: this.withdrawAction, reason: values.reason })
						.then(() => {
							dialog.hide();
							return this.reload();
						})
						.catch((e) => {
							const items = ((e.lines && e.lines.length ? e.lines : [__("Could not complete this action")]).map((l) => "<li>" + frappe.utils.escape_html(l) + "</li>"));
							dialog.fields_dict.errors.$wrapper.html('<div role="alert"><ul>' + items.join("") + "</ul></div>");
						});
				},
			});
			dialog.get_primary_btn().addClass("btn-danger");
			dialog.show();
		},
		reload() {
			this.consistencyStale = !!this.consistency;
			this.savedAt = new Date().toLocaleTimeString("vi-VN", { hour: "2-digit", minute: "2-digit" });
			return this.load(this.doc.name);
		},
		// --- kiểm tra nhất quán (FEAT-025, SCR-DSK-009) ---
		runConsistency() {
			this.openCheck();
			this.checking = true;
			return this.call("check_consistency", { procedure: this.doc.name })
				.then((r) => {
					this.consistency = r;
					this.consistencyStale = false;
				})
				.catch(() => {}) // lỗi máy chủ đã hiện ở dải role="alert" (call)
				.finally(() => (this.checking = false));
		},
		closeConsistency() {
			this.consistency = null;
			this.consistencyStale = false;
		},
		focusStepCard(stepId) {
			this.$nextTick(() => {
				const card = this.$el.querySelector('[data-step-card="' + stepId + '"]');
				if (card) {
					card.scrollIntoView({ block: "nearest" });
					const btn = card.querySelector("button");
					if (btn) btn.focus();
				}
			});
		},
		goStep(stepId) {
			this.view = "edit";
			this.select("step", stepId);
			this.focusStepCard(stepId);
		},
		goResource(rowId) {
			const r = (this.doc.resources || []).find((x) => x.resource_row_id === rowId);
			if (r) this.goStep(r.step_id);
		},
		sectionLabel(key) {
			const sec = (this.doc.sections || []).find((x) => x.key === key);
			return sec ? __(sec.title || sec.label) : key;
		},
		goSection(key) {
			const sec = (this.doc.sections || []).find((x) => x.key === key);
			if (sec) this.goTarget({ type: "section", key: sec.label });
		},
		// --- thẩm định và duyệt (FEAT-007, SCR-DSK-010) ---
		callWf(method, args) {
			let serverError = null;
			return Promise.resolve(
				frappe.call({ method: WF + method, args, freeze: false, silent: true, error(r) { serverError = r; } })
			)
				.then((r) => r.message)
				.catch((e) => {
					const err = new Error("workflow call failed");
					err.lines = linesFromError(serverError || (e && e.responseJSON));
					throw err;
				});
		},
		loadReview() {
			this.reviewError = "";
			return this.callWf("get_review", { procedure: this.doc.name })
				.then((r) => {
					this.review = r && r.actions ? r : null;
				})
				.catch((e) => {
					this.review = null;
					this.reviewError = (e.lines && e.lines[0]) || __("You do not have permission to view this procedure");
				});
		},
		stateColor(state) {
			return STATE_COLOR[state] || "gray";
		},
		badge(type, key) {
			const rows = this.allComments.filter((c) => !c.resolved && (type === "step" ? c.target_step_id === key : c.target_section === key));
			return rows.length;
		},
		jump(d) {
			if (!d.target_step_id) this.fullText = true;
			this.select(d.target_step_id ? "step" : "section", d.target_step_id || d.target_section);
			if (d.target_step_id) this.focusStepCard(d.target_step_id);
		},
		download(method) {
			window.open("/api/method/" + WF + method + "?procedure=" + encodeURIComponent(this.doc.name));
		},
		resolve(c, value) {
			return this.run(() => this.callWf("set_comment_resolved", { name: c.name, resolved: value ? 1 : 0 }).then(() => this.loadReview()).catch((e) => (this.error = (e.lines || [])[0] || "")));
		},
		submitComment(target, text, done) {
			const at = (target || ":").indexOf(":");
			const [kind, key] = [(target || ":").slice(0, at), (target || ":").slice(at + 1)];
			const args = { procedure: this.doc.name, comment: text };
			if (kind === "step") args.target_step_id = key;
			else if (kind === "section") args.target_section = key;
			return this.run(() =>
				this.callWf("add_review_comment", args)
					.then(() => {
						if (done) done();
						return this.loadReview();
					})
					.catch((e) => (this.error = (e.lines || [])[0] || ""))
			);
		},
		// Hộp thoại của Desk (không tự tạo kiểu); lỗi máy chủ hiện ngay trong hộp thoại, từng lỗi một dòng.
		openAction(action) {
			const fields = [];
			let message = "";
			if (action === this.reject) fields.push({ fieldname: "reason", fieldtype: "Small Text", label: __("Rejection reason"), reqd: 1 });
			else if (action === "Ban hành") {
				fields.push({ fieldname: "decision_no", fieldtype: "Data", label: __("Decision number"), reqd: 1 });
				fields.push({ fieldname: "effective_date", fieldtype: "Date", label: __("Effective date"), reqd: 1, default: frappe.datetime.get_today() });
				message = __("After issuing, the content of this version cannot be edited.");
			} else if (action === "Gửi duyệt") message = __("After submitting, the procedure cannot be edited until it is returned.");
			else message = __("The procedure will move to") + " " + __(NEXT_LABEL[action]) + ".";
			fields.push({ fieldname: "errors", fieldtype: "HTML" });
			const dialog = new frappe.ui.Dialog({
				title: __(action),
				fields: message ? [{ fieldname: "msg", fieldtype: "HTML", options: "<p>" + frappe.utils.escape_html(message) + "</p>" }, ...fields] : fields,
				primary_action_label: __(action),
				primary_action: (values) => this.doAction(action, values, dialog),
			});
			dialog.show();
		},
		showDialogErrors(dialog, lines) {
			const items = lines.map((l) => "<li>" + frappe.utils.escape_html(l).replace(/(S\d{3})/g, '<a href="#" data-step="$1">$1</a>') + "</li>");
			const html = '<div class="nc-pe__error" role="alert"><strong>' + frappe.utils.escape_html(__("Could not complete this action")) + "</strong><ul>" + items.join("") + "</ul></div>";
			const wrapper = dialog.fields_dict.errors.$wrapper;
			wrapper.html(html);
			wrapper.find("a[data-step]").on("click", (ev) => {
				ev.preventDefault();
				dialog.hide();
				this.goStep(ev.currentTarget.dataset.step);
			});
		},
		doAction(action, values, dialog) {
			const args = { procedure: this.doc.name, action };
			if (values.reason) args.reason = values.reason;
			if (values.decision_no) args.decision_no = values.decision_no;
			if (values.effective_date) args.effective_date = values.effective_date;
			return this.run(() =>
				this.callWf("apply_action", args)
					.then((r) => {
						dialog.hide();
						frappe.show_alert({ message: __("Moved to") + " " + __(r.workflow_state), indicator: "green" });
						return this.refreshList().then(() => this.reload());
					})
					.catch((e) => this.showDialogErrors(dialog, e.lines && e.lines.length ? e.lines : [__("Could not complete the request. See the message from the server.")]))
			);
		},
		// --- biểu mẫu ---
		openForm(kind, row, stepId) {
			this.error = "";
			if (kind === "step")
				this.form = { kind, row, phase: row ? row.phase : "Thực hiện", step_title: row ? row.step_title : "", description: row ? row.description : "" };
			else if (kind === "resource")
				this.form = {
					kind,
					row,
					step_id: row ? row.step_id : stepId,
					resource_type: row ? row.resource_type : "Nhân lực",
					resource_text: row ? row.resource_text : "",
					quantity: row ? row.quantity : null,
					uom: row ? row.uom : this.laborUom,
					headcount: row ? row.headcount : 1,
					linked_name: row ? row.linked_name : "",
				};
			else
				this.form = {
					kind,
					row,
					relation: row ? row.relation : "Chưa có căn cứ",
					legal_document: row ? row.legal_document : "",
					legal_section: row ? row.legal_section : "",
					quote: row ? row.quote : "",
					deviation_reason: row ? row.deviation_reason : "",
				};
			if (kind === "citation") {
				this.loadLegalDocuments();
				this.loadLegalSections(this.form.legal_document);
			}
			this.suggestions = [];
			if (kind === "resource") {
				this.selection = { type: "step", key: this.form.step_id };
			}
			this.$nextTick(() => {
				const el = this.$el.querySelector("[data-form]");
				if (!el) return;
				el.scrollIntoView({ block: "nearest" });
				const field = el.querySelector("select:not([disabled]), input:not([disabled]), textarea");
				if (field) field.focus();
			});
		},
		closeForm() {
			this.form = { kind: "" };
		},
		run(fn) {
			this.busy = true;
			return Promise.resolve(fn())
				.catch(() => {})
				.finally(() => (this.busy = false));
		},
		submitProcedureForm() {
			const f = this.form;
			const create = f.kind === "create";
			const args = create ? { technical_service: f.service, department: f.department } : { source: this.doc.name, technical_service: f.service, department: f.department };
			return this.run(() =>
				this.call(create ? "create_procedure" : "copy_procedure", args)
					.then((r) => this.refreshList().then(() => this.load(r.name)))
					.catch((e) => {
						const message = this.error;
						// FR-PROC-002 / Q3: dẫn tới bản đã có
						return this.call("find_existing", { technical_service: f.service, department: f.department })
							.then((x) => {
								const existing = x.draft || x.published || "";
								if (!existing) {
									// lỗi khác (mã dịch vụ sai, thiếu quyền...): giữ thông báo của máy chủ trong dải lỗi
									this.error = message;
									return;
								}
								this.error = __("This service already has a procedure for the department:");
								this.existing = existing;
							})
							.catch(() => {
								this.error = message;
							});
					})
			);
		},
		saveSection(key) {
			return this.run(() => this.call("save_sections", { procedure: this.doc.name, sections: { [key]: this.drafts[key] } }).then(() => {
				this.saved = { ...this.saved, [key]: this.drafts[key] };
				return this.reload();
			}));
		},
		submitStep() {
			const f = this.form;
			const base = { procedure: this.doc.name, phase: f.phase, step_title: f.step_title, description: f.description };
			return this.run(() =>
				this.call(f.row ? "update_step" : "add_step", f.row ? { ...base, step_id: f.row.step_id } : base).then(() => this.reload())
			);
		},
		deleteStep(st) {
			frappe.confirm(__("Delete this step?"), () =>
				this.run(() => this.call("delete_step", { procedure: this.doc.name, step_id: st.step_id }).then(() => this.reload()))
			);
		},
		move(i, delta, ev) {
			const order = this.doc.steps.map((s) => s.step_id);
			[order[i], order[i + delta]] = [order[i + delta], order[i]];
			const key = ev.currentTarget.dataset.move;
			const stepId = key.split(":")[0];
			return this.run(() => this.call("reorder_steps", { procedure: this.doc.name, order }).then(() => this.reload())).then(() =>
				// K3: chỉ đặt tiêu điểm sau khi busy về false (nút hết disabled)
				this.$nextTick(() => {
					// ASM-064: ở biên nút vừa bấm bị khóa, chuyển sang nút còn lại của cùng bước
					const btn =
						this.$el.querySelector(`[data-move="${key}"]:not([disabled])`) ||
						this.$el.querySelector(`[data-move^="${stepId}:"]:not([disabled])`);
					if (btn) btn.focus();
				})
			);
		},
		onType() {
			this.form.uom = this.isLabor ? this.laborUom : "";
			this.form.linked_name = "";
			this.suggestions = [];
		},
		suggest() {
			if (!this.isLabor) return (this.suggestions = []);
			return this.call("suggest_catalog", { resource_type: this.form.resource_type, text: this.form.resource_text })
				.then((r) => {
					this.suggestions = r || [];
					const hit = this.suggestions.find((s) => s.label === this.form.resource_text);
					this.form.linked_name = hit ? hit.name : "";
				})
				.catch(() => {});
		},
		submitResource() {
			const f = this.form;
			const common = { procedure: this.doc.name, resource_text: f.resource_text, quantity: f.quantity, uom: this.isLabor ? this.laborUom : f.uom, headcount: this.isLabor ? f.headcount : null, linked_name: f.linked_name || "" };
			const call = f.row
				? this.call("update_resource", { ...common, resource_row_id: f.row.resource_row_id, step_id: f.step_id })
				: this.call("add_resource", { ...common, step_id: f.step_id, resource_type: f.resource_type });
			return this.run(() => call.then(() => this.reload()));
		},
		deleteResource(r) {
			frappe.confirm(__("Delete this resource?"), () =>
				this.run(() => this.call("delete_resource", { procedure: this.doc.name, resource_row_id: r.resource_row_id }).then(() => this.reload()))
			);
		},
		submitCitation() {
			const f = this.form;
			const target = this.selection.type === "step" ? { target_step_id: this.selection.key } : { target_section: this.selection.key };
			const body = { procedure: this.doc.name, relation: f.relation, legal_document: f.legal_document || "", legal_section: f.legal_section || "", quote: f.quote || "", deviation_reason: f.deviation_reason || "" };
			return this.run(() =>
				(f.row ? this.call("update_citation", { ...body, citation: f.row.name }) : this.call("add_citation", { ...body, ...target })).then(() => this.reload())
			);
		},
		deleteCitation(c) {
			frappe.confirm(__("Delete this citation?"), () =>
				this.run(() => this.call("delete_citation", { procedure: this.doc.name, citation: c.name }).then(() => this.reload()))
			);
		},
	},
};
</script>

<style>
/* Bảng màu --nc-* khai ở /assets/normcore/css/normcore.css (AMD-QTKT-UI-01), có giá trị cho giao diện sáng và tối.
   Không dùng scoped: StepForm, ReviewThread dùng chung các lớp nc-pe__*. */
.nc-pe {
	max-width: 1280px;
	margin: 0 auto;
	padding: 24px;
	border-radius: 16px;
	background: var(--nc-ground);
	color: var(--nc-text);
	font-size: 15px;
	line-height: 22px;
}
.nc-pe__page,
.nc-pe__main,
.nc-pe__side {
	display: flex;
	flex-direction: column;
	min-width: 0;
}
.nc-pe__page {
	gap: 20px;
}
.nc-pe p,
.nc-pe h2,
.nc-pe h3,
.nc-pe h4,
.nc-pe ul,
.nc-pe ol,
.nc-pe dl,
.nc-pe blockquote {
	margin: 0;
}
.nc-pe ul,
.nc-pe ol {
	padding: 0;
	list-style: none;
}
.nc-pe .btn.btn {
	min-height: 44px;
	border-radius: 8px;
	border: 1px solid var(--nc-line-strong);
	background: var(--nc-surface);
	color: var(--nc-text);
	font-size: 15px;
	font-weight: 600;
	box-shadow: none;
}
/* Desk v16 đặt đệm nút bằng .btn:not(.btn-md):not(.btn-lg):not(.btn-xs) nên phải nêu đủ các :not() */
.nc-pe .btn:not(.btn-md):not(.btn-lg):not(.btn-xs) {
	padding: 0 18px;
}
.nc-pe summary.btn {
	display: inline-flex;
	align-items: center;
}
.nc-pe .btn.btn:hover:not(:disabled) {
	background: var(--nc-ground);
}
.nc-pe .btn.btn-primary,
.nc-pe .btn.btn-primary:hover:not(:disabled) {
	border-color: var(--nc-strong);
	background: var(--nc-strong);
	color: var(--nc-on-strong);
}
.nc-pe .btn.btn:disabled {
	border-color: var(--nc-line);
	background: var(--nc-line);
	color: var(--nc-muted);
	opacity: 1;
	cursor: not-allowed;
}
.nc-pe .form-control {
	height: auto;
	min-height: 44px;
	padding: 10px 12px;
	border: 1px solid var(--nc-line-strong);
	border-radius: 4px;
	background: var(--nc-surface);
	color: var(--nc-text);
	font-size: 15px;
	line-height: 22px;
	box-shadow: none;
}
.nc-pe input::placeholder,
.nc-pe textarea::placeholder {
	color: var(--text-muted);
	opacity: 1;
}
.nc-pe button:focus-visible,
.nc-pe a:focus-visible,
.nc-pe summary:focus-visible,
.nc-pe input:focus-visible,
.nc-pe select:focus-visible,
.nc-pe textarea:focus-visible {
	outline: 2px solid var(--nc-accent);
	outline-offset: 2px;
}
.nc-pe__title {
	font-size: 26px;
	line-height: 34px;
	font-weight: 600;
}
.nc-pe__h2 {
	font-size: 20px;
	line-height: 28px;
	font-weight: 600;
}
.nc-pe__h3 {
	font-size: 16px;
	line-height: 24px;
	font-weight: 600;
}
.nc-pe__h4 {
	margin-top: 8px;
	font-size: 14px;
	font-weight: 600;
}
.nc-pe__sub {
	font-size: 14px;
	line-height: 20px;
	color: var(--nc-muted);
}
.nc-pe__dim {
	color: var(--nc-muted);
}
.nc-pe__small {
	display: block;
	font-size: 12px;
	line-height: 18px;
	font-weight: 400;
	color: var(--nc-muted);
}
.nc-pe__over {
	font-size: 12px;
	line-height: 16px;
	font-weight: 600;
	letter-spacing: 1px;
	text-transform: uppercase;
	color: var(--nc-muted);
}
.nc-pe__head,
.nc-pe__stack {
	display: flex;
	flex-direction: column;
	gap: 14px;
}
.nc-pe__headrow {
	display: flex;
	flex-wrap: wrap;
	align-items: flex-end;
	justify-content: space-between;
	gap: 12px 16px;
}
.nc-pe__headtext {
	display: flex;
	flex: 1 1 360px;
	flex-direction: column;
	gap: 6px;
	min-width: 0;
}
.nc-pe__meta,
.nc-pe__row,
.nc-pe__acts,
.nc-pe__bar,
.nc-pe__todo {
	display: flex;
	flex-wrap: wrap;
	align-items: center;
	gap: 8px 10px;
}
.nc-pe__acts {
	gap: 0 16px;
}
.nc-pe__moves {
	display: inline-flex;
	gap: 16px;
	margin-left: auto;
}
.nc-pe__select {
	max-width: 420px;
}
.nc-pe__stages {
	display: flex;
	flex-wrap: wrap;
	gap: 8px 12px;
}
.nc-pe__stage {
	display: inline-flex;
	align-items: center;
	gap: 8px;
	font-size: 14px;
	font-weight: 500;
}
.nc-pe__stage:not(:last-child)::after {
	content: "";
	width: 28px;
	height: 2px;
	margin-left: 4px;
	background: var(--nc-line);
}
.nc-pe__stage--done:not(:last-child)::after {
	background: var(--nc-mint);
}
.nc-pe__stage--current {
	font-weight: 700;
}
.nc-pe__stage--todo {
	color: var(--nc-muted);
}
.nc-pe__stageno {
	display: inline-flex;
	flex: 0 0 auto;
	align-items: center;
	justify-content: center;
	width: 28px;
	height: 28px;
	border: 1px solid var(--nc-line-strong);
	border-radius: 50%;
	font-size: 13px;
	font-weight: 700;
}
.nc-pe__stage--done .nc-pe__stageno,
.nc-pe__level--done .nc-pe__stageno {
	border-color: var(--nc-mint);
	background: var(--nc-mint);
	color: var(--nc-on-mint);
}
.nc-pe__stage--current .nc-pe__stageno,
.nc-pe__level--current .nc-pe__stageno {
	border-color: var(--nc-strong);
	background: var(--nc-strong);
	color: var(--nc-on-strong);
}
.nc-pe__pill {
	display: inline-flex;
	align-items: center;
	gap: 6px;
	padding: 2px 10px;
	border: 0;
	border-radius: 999px;
	background: var(--nc-line);
	color: var(--nc-text);
	font-size: 13px;
	line-height: 20px;
	font-weight: 600;
	white-space: nowrap;
}
.nc-pe__pill::before {
	content: "";
	width: 6px;
	height: 6px;
	border-radius: 50%;
	background: currentColor;
}
.nc-pe__pill--green {
	background: var(--nc-green-bg);
	color: var(--nc-green);
}
.nc-pe__pill--orange {
	background: var(--nc-orange-bg);
	color: var(--nc-orange);
}
.nc-pe__pill--red {
	background: var(--nc-red-bg);
	color: var(--nc-red);
}
.nc-pe__pill--purple {
	background: var(--nc-purple-bg);
	color: var(--nc-purple);
}
.nc-pe__panel {
	display: flex;
	flex-direction: column;
	gap: 12px;
	padding: 20px;
	border: 1px solid var(--nc-line);
	border-radius: 16px;
	background: var(--nc-surface);
}
.nc-pe__todo {
	padding: 10px 16px;
	border: 1px solid var(--nc-line);
	border-radius: 8px;
	background: var(--nc-surface);
	font-size: 14px;
}
.nc-pe__notice,
.nc-pe__error {
	padding: 10px 16px;
	border: 1px solid var(--nc-line);
	border-radius: 8px;
	background: var(--nc-surface);
	font-size: 14px;
}
.nc-pe__notice--warn {
	border-color: var(--nc-orange);
	background: var(--nc-orange-bg);
}
.nc-pe__error {
	border-color: var(--nc-red);
	background: var(--nc-red-bg);
	color: var(--nc-red);
}
.nc-pe__cols {
	display: flex;
	flex-wrap: wrap;
	align-items: flex-start;
	gap: 20px;
}
.nc-pe__main {
	flex: 999 1 440px;
	gap: 12px;
}
.nc-pe__side {
	flex: 1 1 270px;
	gap: 16px;
}
.nc-pe__nav {
	flex: 1 1 220px;
	max-width: 260px;
	padding: 12px;
	border: 1px solid var(--nc-line);
	border-radius: 16px;
	background: var(--nc-surface);
}
.nc-pe__ainote {
	flex: 1 1 100%;
	color: var(--nc-muted);
}
/* Danh sách phần và bảng căn cứ đứng yên khi cuộn danh sách bước dài (dưới thanh đầu trang của Desk) */
@media (min-width: 1100px) {
	.nc-pe__nav,
	.nc-pe__side {
		position: sticky;
		top: calc(var(--navbar-height, 48px) + var(--page-head-height, 60px) + 8px);
		max-height: calc(100vh - var(--navbar-height, 48px) - var(--page-head-height, 60px) - 16px);
		overflow-y: auto;
	}
}
.nc-pe__nav > .nc-pe__over {
	padding: 8px 12px;
}
.nc-pe__navbtn {
	display: flex;
	align-items: center;
	justify-content: space-between;
	gap: 8px;
	width: 100%;
	min-height: 44px;
	padding: 8px 12px;
	border: 0;
	border-radius: 8px;
	background: none;
	color: var(--nc-text);
	text-align: left;
}
.nc-pe__navbtn:hover {
	background: var(--nc-ground);
}
.nc-pe__navbtn[aria-current] {
	background: var(--nc-accent-bg);
	color: var(--nc-accent-text);
	font-weight: 600;
}
.nc-pe__navnote {
	flex: 0 0 auto;
	font-size: 12px;
	line-height: 16px;
	font-weight: 600;
}
.nc-pe__navnote--green {
	color: var(--nc-green);
}
.nc-pe__navnote--orange {
	color: var(--nc-orange);
}
.nc-pe__navnote--red {
	color: var(--nc-red);
}
.nc-pe__phase {
	margin-top: 8px;
}
.nc-pe__card {
	display: flex;
	gap: 10px;
	padding: 16px;
	border: 1px solid var(--nc-line);
	border-radius: 8px;
	background: var(--nc-surface);
}
.nc-pe__card--ai {
	border: 1px dashed var(--nc-purple);
	background: var(--nc-purple-soft);
}
.nc-pe__card--sel {
	outline: 2px solid var(--nc-strong);
	outline-offset: -1px;
}
.nc-pe__card--over {
	border-color: var(--nc-accent);
	background: var(--nc-accent-bg);
}
.nc-pe__cardbody {
	display: flex;
	flex: 1 1 auto;
	flex-direction: column;
	gap: 8px;
	min-width: 0;
}
.nc-pe__drag {
	align-self: flex-start;
	padding: 0 2px;
	color: var(--nc-muted);
	cursor: grab;
	user-select: none;
}
.nc-pe__code {
	font-size: 13px;
	color: var(--nc-muted);
}
.nc-pe__steptitle {
	font-size: 16px;
	line-height: 24px;
	font-weight: 600;
}
.nc-pe__link,
.nc-pe__textbtn {
	padding: 0;
	border: 0;
	background: none;
	color: inherit;
	font: inherit;
	text-align: left;
}
.nc-pe__link {
	font-weight: 600;
}
.nc-pe__link:hover,
.nc-pe__textbtn:hover:not(:disabled) {
	text-decoration: underline;
	text-underline-offset: 3px;
}
.nc-pe__textbtn {
	min-height: 36px;
	color: var(--nc-accent);
	font-size: 14px;
	font-weight: 600;
	white-space: nowrap;
}
.nc-pe__textbtn--danger {
	color: var(--nc-red);
}
.nc-pe__textbtn:disabled {
	color: var(--nc-muted);
	cursor: not-allowed;
}
.nc-pe__desc {
	color: var(--nc-muted);
	white-space: pre-line;
	overflow-wrap: anywhere;
}
.nc-pe__scroll {
	position: relative; /* giữ nhãn .sr-only nằm trong khung cuộn */
	overflow-x: auto;
	contain: inline-size; /* bảng rộng cuộn trong khung, không đẩy rộng cả trang trên điện thoại */
	border: 1px solid var(--nc-line);
	border-radius: 8px;
	background: var(--nc-surface);
}
.nc-pe__table {
	width: 100%;
	min-width: 480px;
	border-collapse: collapse;
	font-size: 14px;
	line-height: 20px;
}
.nc-pe__table th,
.nc-pe__table td {
	padding: 8px 10px;
	text-align: left;
	vertical-align: top;
}
.nc-pe__table tbody th {
	font-weight: 500;
}
.nc-pe__table thead th {
	background: var(--nc-ground);
	color: var(--nc-muted);
	font-size: 12px;
	font-weight: 600;
	white-space: nowrap;
}
.nc-pe__table tbody tr {
	border-top: 1px solid var(--nc-line);
}
.nc-pe__row--ai {
	background: var(--nc-purple-soft);
}
.nc-pe__rowacts {
	white-space: nowrap;
}
.nc-pe__rowacts .nc-pe__textbtn {
	min-height: 24px;
	margin-right: 10px;
}
.nc-pe__form {
	display: flex;
	flex-direction: column;
	gap: 12px;
}
.nc-pe__form--in {
	padding-top: 4px;
}
.nc-pe__fields {
	display: flex;
	flex-wrap: wrap;
	gap: 12px;
}
.nc-pe__field {
	display: flex;
	flex: 1 1 110px;
	flex-direction: column;
	gap: 6px;
	min-width: 0;
	margin: 0;
	font-size: 14px;
	font-weight: 600;
}
.nc-pe__form > .nc-pe__field,
.nc-pe__cardbody > .nc-pe__field,
.nc-pe__cite > .nc-pe__field {
	flex: 0 0 auto;
}
.nc-pe__field--wide {
	flex: 3 1 220px;
}
.nc-pe__field label,
.nc-pe__label {
	margin: 0;
	font-size: 14px;
	font-weight: 600;
}
.nc-pe__field .form-control {
	font-weight: 400;
}
.nc-pe__text {
	resize: vertical;
}
.nc-pe__cite {
	display: flex;
	flex-direction: column;
	gap: 10px;
}
.nc-pe__cite + .nc-pe__cite {
	padding-top: 12px;
	border-top: 1px solid var(--nc-line);
}
.nc-pe__legal {
	font-size: 14px;
	font-weight: 600;
}
.nc-pe__quote {
	padding: 10px 14px;
	border: 0;
	border-radius: 8px;
	background: var(--nc-ground);
	color: var(--nc-text);
	font-size: 14px;
	white-space: pre-line;
	overflow-wrap: anywhere;
}
.nc-pe__rels {
	display: flex;
	flex-direction: column;
	gap: 6px;
}
.nc-pe__rel {
	min-height: 40px;
	padding: 0 12px;
	border: 1px solid var(--nc-line-strong);
	border-radius: 8px;
	background: var(--nc-surface);
	color: var(--nc-text);
	font-size: 14px;
	text-align: left;
}
.nc-pe__rel[aria-pressed="true"] {
	border-color: var(--nc-strong);
	background: var(--nc-strong);
	color: var(--nc-on-strong);
}
.nc-pe__issues li {
	display: flex;
	align-items: center;
	gap: 12px;
	padding: 8px 0;
	border-bottom: 1px solid var(--nc-line);
}
.nc-pe__issues li:last-child {
	border-bottom: 0;
}
.nc-pe__issuetext {
	flex: 1 1 auto;
	min-width: 0;
}
.nc-pe__mark {
	width: 18px;
	font-weight: 700;
	text-align: center;
}
.nc-pe__mark--red {
	color: var(--nc-red);
}
.nc-pe__mark--orange {
	color: var(--nc-orange);
}
.nc-pe__mark--green {
	color: var(--nc-green);
}
.nc-pe__after {
	display: flex;
	flex-direction: column;
	gap: 12px;
	counter-reset: nc-after;
}
.nc-pe__after li {
	position: relative;
	padding-left: 40px;
	counter-increment: nc-after;
}
.nc-pe__after li::before {
	content: counter(nc-after);
	position: absolute;
	top: 0;
	left: 0;
	width: 28px;
	height: 28px;
	border: 1px solid var(--nc-line-strong);
	border-radius: 50%;
	color: var(--nc-muted);
	font-size: 13px;
	font-weight: 600;
	line-height: 26px;
	text-align: center;
}
.nc-pe__after span,
.nc-pe__levels .nc-pe__sub {
	display: block;
	font-size: 14px;
	color: var(--nc-muted);
}
.nc-pe__levels {
	display: flex;
	flex-wrap: wrap;
	gap: 12px;
}
.nc-pe__levels li {
	display: flex;
	flex: 1 1 200px;
	align-items: center;
	gap: 12px;
	padding: 12px 16px;
	border: 1px solid var(--nc-line);
	border-radius: 8px;
	background: var(--nc-surface);
}
.nc-pe__devs {
	display: grid;
	grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
	gap: 12px;
}
.nc-pe__card--dev {
	flex-direction: column;
	gap: 8px;
}
.nc-pe__readsec {
	padding: 12px 0;
	border-top: 1px solid var(--nc-line);
}
.nc-pe__read {
	margin-top: 6px;
	white-space: pre-wrap;
	overflow-wrap: anywhere;
}
.nc-pe__steps > li {
	border-top: 1px solid var(--nc-line);
}
.nc-pe__steprow {
	display: flex;
	flex-wrap: wrap;
	align-items: center;
	gap: 6px 12px;
	width: 100%;
	min-height: 48px;
	padding: 8px 0;
	border: 0;
	background: none;
	color: inherit;
	text-align: left;
}
.nc-pe__steprow .nc-pe__navnote:not(.nc-pe__navnote--orange) {
	color: var(--nc-muted);
	font-weight: 400;
}
.nc-pe__stepname {
	flex: 1 1 200px;
	font-weight: 500;
}
.nc-pe__stepbody,
.nc-pe__thread {
	display: flex;
	flex-direction: column;
	gap: 12px;
}
.nc-pe__stepbody {
	padding: 0 0 16px 44px;
}
.nc-pe__comment {
	padding: 12px 14px;
	border-radius: 8px;
	background: var(--nc-ground);
}
.nc-pe__comment--done p {
	color: var(--nc-muted);
}
.nc-pe__only {
	display: inline-flex;
	align-items: center;
	gap: 8px;
	min-height: 32px;
	margin: 0;
	font-size: 14px;
	font-weight: 400;
}
.nc-pe__facts dt {
	font-size: 13px;
	font-weight: 400;
	color: var(--nc-muted);
}
.nc-pe__facts dd {
	margin: 0 0 8px;
	font-weight: 600;
}
.nc-pe__menu {
	position: relative;
}
.nc-pe__menu > summary {
	list-style: none;
	cursor: pointer;
}
.nc-pe__menu > summary::-webkit-details-marker {
	display: none;
}
.nc-pe__menu-list {
	position: absolute;
	right: 0;
	z-index: 5;
	display: flex;
	flex-direction: column;
	min-width: 240px;
	margin-top: 4px;
	padding: 4px;
	border: 1px solid var(--nc-line);
	border-radius: 8px;
	background: var(--nc-surface);
	box-shadow: var(--shadow-md, none);
}
.nc-pe__menu-item {
	min-height: 40px;
	padding: 8px 12px;
	border: 0;
	border-radius: 4px;
	background: none;
	color: var(--nc-text);
	text-align: left;
}
.nc-pe__menu-item:hover,
.nc-pe__menu-item:focus-visible {
	background: var(--nc-ground);
}
.nc-pe__menu-item--danger {
	color: var(--nc-red);
}
@media (max-width: 768px) {
	.nc-pe {
		padding: 16px;
	}
	.nc-pe__nav {
		max-width: none;
	}
	.nc-pe__stepbody {
		padding-left: 0;
	}
	.nc-pe__head {
		position: relative;
	}
	.nc-pe__menu {
		position: static;
	}
	.nc-pe__menu-list {
		right: 0;
		left: 0;
	}
	.nc-pe__textbtn {
		min-height: 44px;
	}
}
</style>
