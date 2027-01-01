<?php
/**
 * Title: Donate Call To Action
 * Slug: alnawawi/donate
 * Categories: call-to-action, featured
 * Keywords: donate, support, charity, sadaqah
 * Viewport Width: 1400
 *
 * @package AlNawawiTheme
 */

?>
<!-- wp:group {"className":"anw-cta","align":"full","layout":{"type":"default"}} -->
<div class="wp-block-group alignfull anw-cta">
	<!-- wp:group {"className":"anw-cta__inner","layout":{"type":"default"}} -->
	<div class="wp-block-group anw-cta__inner">
		<!-- wp:paragraph {"className":"anw-eyebrow"} -->
		<p class="anw-eyebrow">Support the Centre</p>
		<!-- /wp:paragraph -->

		<!-- wp:heading -->
		<h2 class="wp-block-heading">Help Al Nawawi Centre thrive</h2>
		<!-- /wp:heading -->

		<!-- wp:paragraph -->
		<p>Your generosity keeps the prayer hall open, sustains our learning programs and helps us support families in need. Every contribution, large or small, makes a difference.</p>
		<!-- /wp:paragraph -->

		<!-- wp:buttons {"layout":{"type":"flex","justifyContent":"center"}} -->
		<div class="wp-block-buttons">
			<!-- wp:button {"className":"anw-btn anw-btn--gold"} -->
			<div class="wp-block-button anw-btn anw-btn--gold"><a class="wp-block-button__link wp-element-button" href="<?php echo esc_url( home_url( '/donate/' ) ); ?>">Support Al Nawawi Centre</a></div>
			<!-- /wp:button -->

			<!-- wp:button {"className":"anw-btn anw-btn--ghost"} -->
			<div class="wp-block-button anw-btn anw-btn--ghost"><a class="wp-block-button__link wp-element-button" href="<?php echo esc_url( home_url( '/contact/' ) ); ?>">Contact us</a></div>
			<!-- /wp:button -->
		</div>
		<!-- /wp:buttons -->
	</div>
	<!-- /wp:group -->
</div>
<!-- /wp:group -->
