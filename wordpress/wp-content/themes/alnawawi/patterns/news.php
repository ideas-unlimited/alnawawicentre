<?php
/**
 * Title: News & Updates
 * Slug: alnawawi/news
 * Categories: featured, query
 * Keywords: news, updates, posts, resources
 * Viewport Width: 1400
 *
 * @package AlNawiTheme
 */

?>
<!-- wp:group {"className":"anw-section anw-news","align":"full","layout":{"type":"default"}} -->
<div class="wp-block-group alignfull anw-section anw-news">
	<!-- wp:group {"className":"anw-section__inner","layout":{"type":"default"}} -->
	<div class="wp-block-group anw-section__inner">
		<!-- wp:group {"className":"anw-section__head anw-section__head--center","layout":{"type":"default"}} -->
		<div class="wp-block-group anw-section__head anw-section__head--center">
			<!-- wp:paragraph {"className":"anw-eyebrow"} -->
			<p class="anw-eyebrow">Latest updates</p>
			<!-- /wp:paragraph -->

			<!-- wp:heading {"className":"anw-section__title"} -->
			<h2 class="wp-block-heading anw-section__title">News &amp; resources</h2>
			<!-- /wp:heading -->

			<!-- wp:paragraph {"className":"anw-section__lead anw-section__lead--center"} -->
			<p class="anw-section__lead anw-section__lead--center">Project updates, announcements and beneficial resources from the Al Nawawi Centre team.</p>
			<!-- /wp:paragraph -->
		</div>
		<!-- /wp:group -->

		<!-- wp:latest-posts {"postsToShow":3,"displayPostDate":true,"displayFeaturedImage":false,"postLayout":"grid","columns":3,"excerptLength":24,"className":"anw-latest-posts"} /-->

		<!-- wp:buttons {"className":"anw-news__more","layout":{"type":"flex","justifyContent":"center"}} -->
		<div class="wp-block-buttons anw-news__more">
			<!-- wp:button -->
			<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="<?php echo esc_url( home_url( '/news/' ) ); ?>">View all news &amp; updates</a></div>
			<!-- /wp:button -->
		</div>
		<!-- /wp:buttons -->
	</div>
	<!-- /wp:group -->
</div>
<!-- /wp:group -->
