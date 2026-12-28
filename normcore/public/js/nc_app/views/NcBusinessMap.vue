<template>
	<div>
		<header class="top">
			<a class="brand" href="#chon">NormCore</a>
			<nav><a href="#ban-do" aria-current="page">{{ __("Bản đồ nghiệp vụ") }}</a></nav>
		</header>
		<div class="band">
			<h1>{{ __("Bản đồ nghiệp vụ") }}</h1>
			<p class="mut">{{ __("Mỗi màn hình SCR-DSK của Desk có một màn hình tương ứng trên /nc.") }}</p>
		</div>
		<main class="cols">
			<section v-for="[title, rows] in BANDO" :key="title" class="card">
				<h2>{{ __(title) }}</h2>
				<table class="t">
					<tbody>
						<tr v-for="[scr, name, screen] in rows" :key="scr + screen + name">
							<td class="nw">{{ scr ? "SCR-DSK-" + scr : "—" }}</td>
							<td>{{ __(name) }}</td>
							<td><a :href="'#' + screen">#{{ screen }}</a></td>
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
