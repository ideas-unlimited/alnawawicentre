<?php
/**
 * Title: Programs & Classes
 * Slug: alnawawi/programs
 * Categories: columns, featured
 * Keywords: programs, classes, quran, halaqa, lessons
 * Viewport Width: 1400
 *
 * @package AlNawiTheme
 */

$anw_programs = array(
	array(
		'number' => '01',
		'title'  => 'Weekly Lessons',
		'text'   => 'Weekly lessons in English and Arabic for the whole family, including tafsir, sirah and sisters’ halaqas.',
		'link'   => '/programs/lessons/',
	),
	array(
		'number' => '02',
		'title'  => 'Quran College',
		'text'   => 'Qur’an classes for kids and adults at all levels: fluency, memorisation and tajweed, with segregated classes.',
		'link'   => '/programs/quran-college/',
	),
	array(
		'number' => '03',
		'title'  => 'Junior Halaqa',
		'text'   => 'Fortnightly halaqas for teen girls and boys, plus Circle of Light for faith and self-development.',
		'link'   => '/programs/halaqa/',
	),
);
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

		<!-- wp:columns -->
		<div class="wp-block-columns">
			<?php foreach ( $anw_programs as $anw_program ) : ?>
			<!-- wp:column -->
			<div class="wp-block-column">
				<!-- wp:group {"className":"anw-card","layout":{"type":"default"}} -->
				<div class="wp-block-group anw-card">
					<!-- wp:html -->
					<span class="anw-card__icon" aria-hidden="true"><?php echo esc_html( $anw_program['number'] ); ?></span>
					<!-- /wp:html -->
					<!-- wp:heading {"level":3} -->
					<h3 class="wp-block-heading"><?php echo esc_html( $anw_program['title'] ); ?></h3>
					<!-- /wp:heading -->
					<!-- wp:paragraph -->
					<p><?php echo esc_html( $anw_program['text'] ); ?></p>
					<!-- /wp:paragraph -->
					<!-- wp:paragraph {"className":"anw-card__link"} -->
					<p class="anw-card__link"><a href="<?php echo esc_url( home_url( $anw_program['link'] ) ); ?>">View program</a></p>
					<!-- /wp:paragraph -->
				</div>
				<!-- /wp:group -->
			</div>
			<!-- /wp:column -->
			<?php endforeach; ?>
		</div>
		<!-- /wp:columns -->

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
