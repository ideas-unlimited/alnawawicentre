<?php
/**
 * Title: Home Hero
 * Slug: alnawawi/hero
 * Categories: banner, featured
 * Keywords: home, hero, welcome, vision
 * Viewport Width: 1400
 *
 * @package AlNawiTheme
 */

?>
<!-- wp:group {"className":"anw-hero","align":"full","layout":{"type":"default"}} -->
<div class="wp-block-group alignfull anw-hero">
	<!-- wp:group {"className":"anw-hero__inner","layout":{"type":"default"}} -->
	<div class="wp-block-group anw-hero__inner">
		<!-- wp:paragraph {"className":"anw-eyebrow"} -->
		<p class="anw-eyebrow">Masjid Imam Nawawi · Chester Hill, Sydney</p>
		<!-- /wp:paragraph -->

		<!-- wp:heading {"level":1,"className":"anw-hero__title"} -->
		<h1 class="wp-block-heading anw-hero__title">A new home for Islam in Australia — reviving leadership through tradition</h1>
		<!-- /wp:heading -->

		<!-- wp:paragraph {"className":"anw-hero__lead"} -->
		<p class="anw-hero__lead">A state-of-the-art mosque, a pioneering Shari'ah college, a research institute and facilities for youth and women — serving the whole community.</p>
		<!-- /wp:paragraph -->

		<!-- wp:buttons {"className":"anw-hero__actions","layout":{"type":"flex","justifyContent":"center","flexWrap":"wrap"}} -->
		<div class="wp-block-buttons anw-hero__actions">
			<!-- wp:button {"className":"anw-btn anw-btn--gold"} -->
			<div class="wp-block-button anw-btn anw-btn--gold"><a class="wp-block-button__link wp-element-button" href="<?php echo esc_url( home_url( '/donate/' ) ); ?>">Support the vision</a></div>
			<!-- /wp:button -->

			<!-- wp:button {"className":"anw-btn anw-btn--ghost"} -->
			<div class="wp-block-button anw-btn anw-btn--ghost"><a class="wp-block-button__link wp-element-button" href="<?php echo esc_url( home_url( '/programs/' ) ); ?>">Explore our programs</a></div>
			<!-- /wp:button -->
		</div>
		<!-- /wp:buttons -->
	</div>
	<!-- /wp:group -->
</div>
<!-- /wp:group -->
