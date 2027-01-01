<?php
/**
 * Title: What We Are Building
 * Slug: alnawawi/pillars
 * Categories: columns, featured
 * Keywords: pillars, college, institute, youth, women
 * Viewport Width: 1400
 *
 * @package AlNawiTheme
 */

$anw_pillars = array(
	array(
		'number' => '01',
		'title'  => "Shari'ah College",
		'text'   => 'Quality Islamic education for every level, taught by qualified teachers rooted in the Islamic scholarly tradition.',
		'link'   => '/about/shariah-college/',
	),
	array(
		'number' => '02',
		'title'  => 'Institute for Islamic Thought',
		'text'   => 'Thought leadership and renewal (tajdeed) in a challenging world, bringing scholars and researchers together.',
		'link'   => '/about/institute/',
	),
	array(
		'number' => '03',
		'title'  => 'Empowering Youth',
		'text'   => 'A dynamic youth hub with tailored programs, mentoring and facilities for the next generation of leaders.',
		'link'   => '/about/youth/',
	),
	array(
		'number' => '04',
		'title'  => "Women's Facilities",
		'text'   => "Purpose-built prayer spaces, classes and leadership opportunities for Muslim women.",
		'link'   => '/about/women/',
	),
);
?>
<!-- wp:group {"className":"anw-pillars","align":"full","layout":{"type":"default"}} -->
<div class="wp-block-group alignfull anw-pillars">
	<!-- wp:columns {"className":"anw-pillars__columns"} -->
	<div class="wp-block-columns anw-pillars__columns">
		<?php foreach ( $anw_pillars as $anw_pillar ) : ?>
		<!-- wp:column -->
		<div class="wp-block-column">
			<!-- wp:group {"className":"anw-card","layout":{"type":"default"}} -->
			<div class="wp-block-group anw-card">
				<!-- wp:html -->
				<span class="anw-card__icon" aria-hidden="true"><?php echo esc_html( $anw_pillar['number'] ); ?></span>
				<!-- /wp:html -->
				<!-- wp:heading {"level":3} -->
				<h3 class="wp-block-heading"><?php echo esc_html( $anw_pillar['title'] ); ?></h3>
				<!-- /wp:heading -->
				<!-- wp:paragraph -->
				<p><?php echo esc_html( $anw_pillar['text'] ); ?></p>
				<!-- /wp:paragraph -->
				<!-- wp:paragraph {"className":"anw-card__link"} -->
				<p class="anw-card__link"><a href="<?php echo esc_url( home_url( $anw_pillar['link'] ) ); ?>">Learn more</a></p>
				<!-- /wp:paragraph -->
			</div>
			<!-- /wp:group -->
		</div>
		<!-- /wp:column -->
		<?php endforeach; ?>
	</div>
	<!-- /wp:columns -->
</div>
<!-- /wp:group -->
