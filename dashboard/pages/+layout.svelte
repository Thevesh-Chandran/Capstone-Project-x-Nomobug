<script>
	import '@evidence-dev/tailwind/fonts.css';
	import '../app.css';
	import { EvidenceDefaultLayout } from '@evidence-dev/core-components';
	import { showQueries } from '@evidence-dev/component-utilities/stores';
	// Management viewers never need the SQL panels.
	showQueries.set(false);
	export let data;
	import { onMount } from 'svelte';
	// Buttons such as "Open the call list" open the matching website page (the part with the actions).
	onMount(() => {
		if (window.parent === window) document.documentElement.classList.add('report-standalone');
		const go = (e) => {
			const a = e.target.closest && e.target.closest('[data-to]');
			if (!a || (e.type === 'keydown' && e.key !== 'Enter')) return;
			e.preventDefault();
			try { window.top.location.hash = a.dataset.to; } catch (err) { window.location.href = '/#' + a.dataset.to; }
		};
		document.addEventListener('click', go);
		document.addEventListener('keydown', go);
		return () => { document.removeEventListener('click', go); document.removeEventListener('keydown', go); };
	});
</script>

<div class="embedded-report">
<EvidenceDefaultLayout
	{data}
	title="Nomobug"
	homePageName="Overview"
	builtWithEvidence={false}
	neverShowQueries={true}
	hideTOC={true}
	hideBreadcrumbs={true}
	hideSidebar={true}
	hideHeader={true}
	maxWidth={1320}
>
	<slot slot="content" />
</EvidenceDefaultLayout>
</div>

<style>
	/* Hallmark · Dusk, shared with the staff website: a bone well for the working surface, white cards,
	   Wix Madefor Display over Wix Madefor Text, periwinkle for done and the action, apricot for open or owed */
	@font-face {
		font-family: 'Wix Madefor Display';
		src: url('/wix-madefor-display.woff2') format('woff2-variations'), url('/wix-madefor-display.woff2') format('woff2');
		font-weight: 400 800;
		font-display: swap;
	}
	@font-face {
		font-family: 'Wix Madefor Text';
		src: url('/wix-madefor-text.woff2') format('woff2-variations'), url('/wix-madefor-text.woff2') format('woff2');
		font-weight: 400 800;
		font-display: swap;
	}
	:global(:root) {
		--color-card: #fff;
		--color-ink: oklch(21% 0.016 268);
		--color-ink-2: oklch(30% 0.016 268);
		--color-muted: oklch(47% 0.016 265);
		--color-rule: #dce3ec;
		--color-shell: oklch(17.5% 0.014 268);
		--color-shell-ink: oklch(96% 0.006 75);
		--color-signal: oklch(77% 0.10 274);
		--color-apricot: oklch(83% 0.095 62);
		--font-display: 'Wix Madefor Display', ui-sans-serif, system-ui, sans-serif;
		--font-body: 'Wix Madefor Text', ui-sans-serif, system-ui, sans-serif;
		--radius-card: 12px;
		--radius-inner: 10px;
	}
	:global(html), :global(body) { overflow-x: clip; background: transparent !important; }
	:global(body), :global(main), :global(header) {
		background: transparent !important;
		color: var(--color-ink);
		font-family: var(--font-body) !important;
		font-variant-numeric: tabular-nums;
	}
	:global(article), :global(article *) { font-family: var(--font-body); }
	:global(h1.title) { display: none; }
	/* no empty band under the last card: the website's action band follows straight on */
	:global(article) { padding-bottom: 0 !important; margin-bottom: 0 !important; }
	:global(main) { padding-bottom: 8px !important; }
	:global(.table-footer) { display: none !important; }
	:global(article h2), :global(article h3), :global(.hero h1) { font-family: var(--font-display) !important; }
	:global(article h2) { font-weight: 500; font-size: 1.3rem; letter-spacing: -0.022em; margin-top: 1.8rem; color: var(--color-ink); }

	/* Page title: quiet display weight on the well, no box */
	:global(.hero) { padding: 4px 0 4px; margin: 0 0 22px; }
	:global(.hero h1) { font-size: clamp(1.4rem, 2.8vw, 1.9rem); font-weight: 650; letter-spacing: -0.022em; line-height: 1.05; margin: 0 0 8px; color: var(--color-ink); overflow-wrap: break-word; min-width: 0; }
	:global(.hero p) { margin: 0; color: var(--color-muted); max-width: 62ch; line-height: 1.55; font-size: 1rem; }
	:global(.forecast-dates) { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; }
	:global(.hero .chip) {
		display: inline-block; margin-top: 12px; padding: 4px 12px; border-radius: 999px;
		background: var(--color-card); border: 1px solid var(--color-rule); color: var(--color-ink-2); font-size: 0.8rem; font-weight: 500;
	}

	/* Keep headline figures on a shared surface so they read as one summary. */
	:global(.kpis) {
		display: grid; grid-template-columns: repeat(4, minmax(0, 1fr));
		gap: 12px; margin-bottom: 20px;
	}
	:global(.kpis.three) { grid-template-columns: repeat(3, minmax(0, 1fr)); }
	:global(.kpis.two) { grid-template-columns: repeat(2, minmax(0, 1fr)); }
	:global(.kpis > *) {
		background: var(--color-card); padding: 16px 18px;
		border: 1px solid var(--color-rule); border-radius: 12px;
		box-shadow: inset 0 3px color-mix(in srgb, var(--kpi-color) 50%, var(--color-card));
		margin: 0 !important; min-width: 0 !important; width: auto !important;
		overflow-wrap: anywhere;
	}
	:global(.kpis > *) { --kpi-color: #5B63C9; }
	:global(.kpis > :nth-child(4n+2)) { --kpi-color: #D97E45; }
	:global(.kpis > :nth-child(4n+3)) { --kpi-color: #2E9CB8; }
	:global(.kpis > :nth-child(4n+4)) { --kpi-color: #D9577A; }
	:global(.kpis > * p) { margin: 0; }
	:global(.card.filters) {
		display: flex; flex-wrap: wrap; align-items: center; gap: 8px 16px;
		padding: 0; border: 0; background: transparent; box-shadow: none;
	}

	/* Charts and tables: white cards on the well */
	:global(.card) { background: var(--color-card); border: 1px solid var(--color-rule); border-radius: var(--radius-card); padding: 18px 20px 12px; margin-bottom: 16px; min-width: 0; box-shadow: none; }
	:global(.card h3) { font-family: var(--font-display); font-size: 1.05rem; font-weight: 600; letter-spacing: -0.015em; margin: 0 0 8px; color: var(--color-ink); }
	:global(.card .sub) { font-size: 0.82rem; color: var(--color-muted); margin: 0 0 10px; }
	:global(.row2) { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
	:global(.overview-charts) { grid-template-columns: minmax(0, 1.75fr) minmax(0, 1fr); }
	:global(.overview-toolbar) {
		display: flex; align-items: center; justify-content: space-between;
		flex-wrap: wrap; gap: 8px 16px; margin-block: 0 16px;
	}
	:global(.overview-toolbar .hero) { margin: 0; }
	:global(.overview-toolbar .card.filters) { margin: 0; }

	:global(.row3) { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; }

	:global(.booking-summary) { display: grid; gap: 12px; margin-bottom: 20px; }
	:global(.booking-summary > .card) { padding: 16px 18px; margin: 0; }
	:global(.booking-summary > .card:last-child) { background: color-mix(in srgb, var(--color-signal) 12%, var(--color-card)); }
	:global(.booking-summary p) { margin: 0; color: var(--color-muted); font-size: 0.9rem; line-height: 1.5; }
	:global(.booking-summary .summary-value) {
		font-family: var(--font-display); font-size: clamp(1.2rem, 2vw, 1.4rem); font-weight: 650;
		letter-spacing: -0.02em; line-height: 1.2; margin: 0 0 8px; color: var(--color-ink);
	}
	:global(.booking-summary a.go) { margin-top: 12px; }
	:global(a.go) {
		display: inline-flex; align-items: center; min-height: 36px; padding: 0 14px; border-radius: 999px; cursor: pointer;
		background: var(--color-signal); color: var(--color-shell); font-weight: 600; font-size: 0.86rem; text-decoration: none;
	}
	:global(a.go:hover) { background: var(--color-shell-ink); }
	:global(a.go:focus-visible) { outline: 2px solid var(--color-signal); outline-offset: 2px; }
	:global(.note) { font-size: 0.8rem; color: var(--color-muted); margin: 4px 2px 18px; }
	:global(.metric-guide) {
		margin: 0 0 18px; border: 1px solid var(--color-rule); border-radius: var(--radius-inner);
		background: color-mix(in srgb, var(--color-signal) 8%, var(--color-card));
	}
	:global(.metric-guide > summary) {
		cursor: pointer; color: var(--color-ink); font-weight: 650; padding: 12px 16px;
	}
	:global(.metric-guide > summary:focus-visible) { outline: 2px solid #5B63C9; outline-offset: 2px; }
	:global(.metric-guide > dl) {
		display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 280px), 1fr));
		gap: 10px; padding: 0 12px 12px; margin: 0 !important;
	}
	:global(.metric-guide > dl > div) {
		background: var(--color-card); border: 1px solid var(--color-rule); border-radius: 8px; padding: 10px 12px;
	}
	:global(.metric-guide dt) { font-size: .88rem; font-weight: 650; color: var(--color-ink); }
	:global(.metric-guide dd) {
		margin: 4px 0 0 !important; color: var(--color-muted); line-height: 1.5; font-size: .86rem;
	}


	:global(.embedded-report div:has(> main > article.markdown)) {
		max-width: none !important;
		padding-inline: 0 !important;
	}
	:global(.report-standalone .embedded-report) {
		box-sizing: border-box; max-width: 1440px; margin-inline: auto;
		padding: clamp(14px, 2.6vw, 36px);
	}
	:global(.embedded-report main:has(> article.markdown)) { margin-top: 0 !important; }
	:global(.kpis > *) { background: color-mix(in srgb, var(--kpi-color) 10%, var(--color-card)); }
	:global(.kpis > * > p) { line-height: 1.35 !important; color: var(--color-ink-2); }
	:global(.kpis > * > div.text-xl) {
		font-family: var(--font-display) !important; font-size: clamp(1.25rem, 2.4vw, 1.7rem);
		line-height: 1.15; letter-spacing: -0.025em; font-weight: 650;
	}
	:global(.report-split) { display: grid; gap: 16px; align-items: start; }
	:global(.report-split > *) { min-width: 0; }
	:global(.report-follow-up-charts) { display: grid; gap: 0; }
	@media (min-width: 800px) {
		:global(.booking-summary) { grid-template-columns: repeat(3, minmax(0, 1fr)); }
		:global(.report-split) { grid-template-columns: minmax(210px, 27%) minmax(0, 1fr); }
		:global(.report-follow-up-charts) { grid-template-columns: minmax(0, 2fr) minmax(0, 3fr); gap: 16px; }
		:global(.report-warranty-matrix) { grid-template-columns: minmax(0, 2fr) minmax(0, 3fr); }
	}

	@media (max-width: 900px) {
		:global(.kpis), :global(.kpis.three), :global(.row2), :global(.row3) { grid-template-columns: repeat(2, minmax(0, 1fr)); }
	}
	@media (min-width: 690px) and (max-width: 900px) {
		:global(.overview-charts) { grid-template-columns: minmax(0, 1.55fr) minmax(242px, 1fr); }
	}
	@media (max-width: 689px) {
		:global(.overview-charts) { grid-template-columns: minmax(0, 1fr); }
	}
	@media (max-width: 560px) {
		:global(.row2), :global(.row3) { grid-template-columns: 1fr; }
		:global(.kpis > *) { padding: 12px; }
		:global(.card) { padding: 14px 12px 10px; }
	}
	@media (max-width: 329px) {
		:global(.kpis), :global(.kpis.two), :global(.kpis.three) { grid-template-columns: 1fr; }
	}
</style>
