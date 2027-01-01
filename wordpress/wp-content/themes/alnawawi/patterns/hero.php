<?php
/**
 * Title: Home Hero
 * Slug: alnawawi/hero
 * Categories: banner, featured
 * Keywords: home, hero, welcome
 * Viewport Width: 1400
 *
 * @package AlNawawiTheme
 */

?>
<!-- wp:group {"className":"anw-hero","align":"full","layout":{"type":"default"}} -->
<div class="wp-block-group alignfull anw-hero">
	<!-- wp:group {"className":"anw-hero__inner","layout":{"type":"default"}} -->
	<div class="wp-block-group anw-hero__inner">
		<!-- wp:paragraph {"className":"anw-eyebrow"} -->
		<p class="anw-eyebrow">Faith · Knowledge · Community</p>
		<!-- /wp:paragraph -->

		<!-- wp:heading {"level":1,"className":"anw-hero__title"} -->
		<h1 class="wp-block-heading anw-hero__title">A welcoming place for worship, learning and community</h1>
		<!-- /wp:heading -->

		<!-- wp:paragraph {"className":"anw-hero__lead"} -->
		<p class="anw-hero__lead">Al Nawawi Centre brings people together for daily prayers, Qur'an and Islamic studies, youth and family activities, and support for those in need. Everyone is welcome.</p>
		<!-- /wp:paragraph -->

		<!-- wp:buttons {"className":"anw-hero__actions","layout":{"type":"flex","justifyContent":"center","flexWrap":"wrap"}} -->
		<div class="wp-block-buttons anw-hero__actions">
			<!-- wp:button {"className":"anw-btn anw-btn--gold"} -->
			<div class="wp-block-button anw-btn anw-btn--gold"><a class="wp-block-button__link wp-element-button" href="<?php echo esc_url( home_url( '/programs/' ) ); ?>">Explore our programs</a></div>
			<!-- /wp:button -->

			<!-- wp:button {"className":"anw-btn anw-btn--ghost"} -->
			<div class="wp-block-button anw-btn anw-btn--ghost"><a class="wp-block-button__link wp-element-button" href="#prayer-times">Prayer times</a></div>
			<!-- /wp:button -->
		</div>
		<!-- /wp:buttons -->
	</div>
	<!-- /wp:group -->
</div>
<!-- /wp:group -->
