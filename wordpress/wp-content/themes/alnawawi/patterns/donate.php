<?php
/**
 * Title: Donate Call To Action
 * Slug: alnawawi/donate
 * Categories: call-to-action, featured
 * Keywords: donate, support, charity, sadaqah
 * Viewport Width: 1400
 *
 * @package AlNawiTheme
 */

?>
<!-- wp:group {"className":"anw-cta","align":"full","layout":{"type":"default"}} -->
<div class="wp-block-group alignfull anw-cta">
	<!-- wp:group {"className":"anw-cta__inner","layout":{"type":"default"}} -->
	<div class="wp-block-group anw-cta__inner">
		<!-- wp:paragraph {"className":"anw-eyebrow"} -->
		<p class="anw-eyebrow">Support the vision</p>
		<!-- /wp:paragraph -->

		<!-- wp:heading -->
		<h2 class="wp-block-heading">Your support is needed urgently</h2>
		<!-- /wp:heading -->

		<!-- wp:paragraph -->
		<p>Every donation goes directly to establishing Al Nawawi Centre. Help us build a house of Allah and a lasting legacy for the Muslims of Sydney and Australia.</p>
		<!-- /wp:paragraph -->

		<!-- wp:buttons {"layout":{"type":"flex","justifyContent":"center"}} -->
		<div class="wp-block-buttons">
			<!-- wp:button {"className":"anw-btn anw-btn--gold"} -->
			<div class="wp-block-button anw-btn anw-btn--gold"><a class="wp-block-button__link wp-element-button" href="<?php echo esc_url( home_url( '/donate/' ) ); ?>">Donate now</a></div>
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
