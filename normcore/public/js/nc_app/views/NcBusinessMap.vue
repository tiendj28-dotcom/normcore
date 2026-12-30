<template>
	<div>
		<header class="top">
			<a class="brand" href="#chon">NormCore</a>
			<nav><a href="#ban-do" aria-current="page">{{ __("Bản đồ nghiệp vụ") }}</a></nav>
		</header>
		<div class="band">
			<h1>{{ __("Bản đồ nghiệp vụ") }}</h1>
			<p class="mut">{{ __("Các màn hình theo thứ tự công việc.") }}</p>
		</div>
		<main class="cols">
			<section v-for="[title, rows] in BANDO" :key="title" class="card">
				<h2>{{ __(title) }}</h2>
				<table class="t">
					<tbody>
						<tr v-for="[, name, screen] in rows" :key="screen + name">
							<td><a :href="'#' + screen">{{ __(name) }}</a></td>
						</tr>
					</tbody>
				</table>
			</section>
		</main>
	</div>
</template>

<script>
import { BANDO } from "../screens.js";
import { __ } from "../i18n.js";

export default { name: "NcBusinessMap", setup: () => ({ BANDO, __ }) };
</script>
