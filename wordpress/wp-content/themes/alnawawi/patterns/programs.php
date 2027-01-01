<?php
/**
 * Title: Programs & Classes
 * Slug: alnawawi/programs
 * Categories: columns, featured
 * Keywords: programs, classes, quran, halaqa, lessons
 * Viewport Width: 1400
 *
 * Program cards come from the Programs manager in the Al Nawawi Core plugin
 * (WP Admin → Al Nawawi Centre → Programs).
 *
 * @package AlNawiTheme
 */

$anw_programs_html = do_shortcode( '[alnawawi_programs]' );

?>
<!-- wp:group {"anchor":"programs","className":"anw-section anw-section--white anw-cards","align":"full","layout":{"type":"default"}} -->
<div id="programs" class="wp-block-group alignfull anw-section anw-section--white anw-cards">
	<!-- wp:group {"className":"anw-section__inner","layout":{"type":"default"}} -->
	<div class="wp-block-group anw-section__inner">
		<!-- wp:group {"className":"anw-section__head anw-section__head--center","layout":{"type":"default"}} -->
		<div class="wp-block-group anw-section__head anw-section__head--center">
			<!-- wp:paragraph {"className":"anw-eyebrow"} -->
			<p class="anw-eyebrow">Programs &amp; classes</p>
			<!-- /wp:paragraph -->

			<!-- wp:heading {"className":"anw-section__title"} -->
			<h2 class="wp-block-heading anw-section__title">Learn, connect and grow with us</h2>
			<!-- /wp:heading -->

			<!-- wp:paragraph {"className":"anw-section__lead anw-section__lead--center"} -->
			<p class="anw-section__lead anw-section__lead--center">Classes and halaqas are running now at Al Nawawi Centre. Find the right one for you or your family.</p>
			<!-- /wp:paragraph -->
		</div>
		<!-- /wp:group -->

		<!-- wp:html -->
		<?php echo $anw_programs_html; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- Escaped in the shortcode renderer. ?>
		<!-- /wp:html -->

		<!-- wp:buttons {"layout":{"type":"flex","justifyContent":"center"}} -->
		<div class="wp-block-buttons">
			<!-- wp:button -->
			<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="<?php echo esc_url( home_url( '/programs/' ) ); ?>">Explore all programs</a></div>
			<!-- /wp:button -->
		</div>
		<!-- /wp:buttons -->
	</div>
	<!-- /wp:group -->
</div>
<!-- /wp:group -->
