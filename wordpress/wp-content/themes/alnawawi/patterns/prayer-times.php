<?php
/**
 * Title: Prayer Times Section
 * Slug: alnawawi/prayer-times
 * Categories: columns, featured
 * Keywords: prayer, salah, timetable, jumuah
 * Viewport Width: 1400
 *
 * @package AlNawawiTheme
 */

?>
<!-- wp:group {"anchor":"prayer-times","className":"anw-section anw-section--sand","align":"full","layout":{"type":"default"}} -->
<div id="prayer-times" class="wp-block-group alignfull anw-section anw-section--sand">
	<!-- wp:group {"className":"anw-section__inner","layout":{"type":"default"}} -->
	<div class="wp-block-group anw-section__inner">
		<!-- wp:columns {"className":"anw-prayer-layout"} -->
		<div class="wp-block-columns anw-prayer-layout">
			<!-- wp:column {"verticalAlignment":"center","width":"50%"} -->
			<div class="wp-block-column is-vertically-aligned-center" style="flex-basis:50%">
				<!-- wp:paragraph {"className":"anw-eyebrow"} -->
				<p class="anw-eyebrow">Prayer Times</p>
				<!-- /wp:paragraph -->

				<!-- wp:heading {"className":"anw-section__title"} -->
				<h2 class="wp-block-heading anw-section__title">Join us for prayer</h2>
				<!-- /wp:heading -->

				<!-- wp:paragraph {"className":"anw-section__lead"} -->
				<p class="anw-section__lead">The Centre holds daily congregational prayers and Jumu'ah on Fridays. Whether you pray with us every day or are visiting for the first time, you will find a warm welcome.</p>
				<!-- /wp:paragraph -->

				<!-- wp:paragraph -->
				<p>Prayer times are reviewed regularly. Please check this page or contact the Centre before travelling for a special prayer.</p>
				<!-- /wp:paragraph -->

				<!-- wp:buttons -->
				<div class="wp-block-buttons">
					<!-- wp:button -->
					<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="<?php echo esc_url( home_url( '/prayer-times/' ) ); ?>">Full prayer timetable</a></div>
					<!-- /wp:button -->
				</div>
				<!-- /wp:buttons -->
			</div>
			<!-- /wp:column -->

			<!-- wp:column {"verticalAlignment":"center","width":"50%"} -->
			<div class="wp-block-column is-vertically-aligned-center" style="flex-basis:50%">
				<!-- wp:group {"className":"anw-prayer-card","layout":{"type":"default"}} -->
				<div class="wp-block-group anw-prayer-card">
					<!-- wp:html -->
					<div class="anw-prayer-card__head"><h3>Prayer timetable</h3><span>At the Centre</span></div>
					<!-- /wp:html -->

					<!-- wp:shortcode -->
					[alnawawi_prayer_times]
					<!-- /wp:shortcode -->
				</div>
				<!-- /wp:group -->
			</div>
			<!-- /wp:column -->
		</div>
		<!-- /wp:columns -->
	</div>
	<!-- /wp:group -->
</div>
<!-- /wp:group -->
