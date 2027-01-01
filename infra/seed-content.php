<?php
/**
 * Seed starter content for Al Nawawi Centre.
 *
 * Run through WP-CLI (see infra/seed-content.sh):
 *   wp --allow-root --path=/var/www/alnawawicentre eval-file infra/seed-content.php
 *
 * Idempotent: existing pages and posts are left untouched unless the
 * SEED_FORCE=1 environment variable is set.
 *
 * @package AlNawawiSeed
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

$anw_force = in_array( strtolower( (string) getenv( 'SEED_FORCE' ) ), array( '1', 'true', 'yes' ), true );

// When run from the installed copy under /opt/alnawawicentre the repo root is
// the parent directory of infra/. Fall back to the script's own location.
$anw_repo_dir    = dirname( __DIR__ );
$anw_content_dir = $anw_repo_dir . '/content';
if ( ! is_dir( $anw_content_dir ) ) {
	$anw_content_dir = dirname( dirname( __DIR__ ) ) . '/content';
}
if ( ! is_dir( $anw_content_dir ) ) {
	WP_CLI::error( 'Could not locate the content/ directory next to infra/.' );
}

$anw_home_url = untrailingslashit( home_url() );

// eval-file runs inside a function scope, so expose these to the helper
// functions as constants rather than globals.
define( 'ANW_SEED_CONTENT_DIR', $anw_content_dir );
define( 'ANW_SEED_HOME_URL', $anw_home_url );

/**
 * Read a content file and replace the {{HOME_URL}} placeholder.
 *
 * @param string $relative Relative path under content/.
 * @return string
 */
function anw_seed_read_content( $relative ) {
	$path = ANW_SEED_CONTENT_DIR . '/' . ltrim( $relative, '/' );
	if ( ! is_readable( $path ) ) {
		WP_CLI::error( 'Content file not found: ' . $path );
	}
	$html = file_get_contents( $path ); // phpcs:ignore WordPress.WP.AlternativeFunctions.file_get_contents_file_get_contents
	return str_replace( '{{HOME_URL}}', ANW_SEED_HOME_URL, $html );
}

/**
 * Create or update a page from a content file.
 *
 * @param string      $slug   Page path, e.g. "about" or "about/our-team".
 * @param string      $title  Page title.
 * @param string|null $file   Content file relative to content/ (null = empty).
 * @param int         $order  Menu order.
 * @param bool        $force  Whether to overwrite existing content.
 * @param int         $parent Parent page ID (0 for top level).
 * @return int Page ID.
 */
function anw_seed_page( $slug, $title, $file, $order, $force, $parent = 0 ) {
	$content = $file ? anw_seed_read_content( $file ) : '';
	$page    = get_page_by_path( $slug, OBJECT, 'page' );
	$name    = basename( $slug );

	if ( $page ) {
		$already_seeded = (bool) get_post_meta( $page->ID, '_anw_seeded', true );
		if ( $force || ! $already_seeded ) {
			// Page exists but was not created by this seeder (for example the
			// draft Privacy Policy page that WordPress creates automatically).
			wp_update_post(
				wp_slash(
					array(
						'ID'           => $page->ID,
						'post_name'    => $name,
						'post_title'   => $title,
						'post_content' => $content,
						'post_parent'  => $parent,
						'menu_order'   => $order,
						'post_status'  => 'publish',
					)
				)
			);
			update_post_meta( $page->ID, '_anw_seeded', 1 );
			WP_CLI::log( "  updated page: {$title} (/{$slug}/)" );
		} else {
			WP_CLI::log( "  exists, skipped: {$title} (/{$slug}/)" );
		}
		return (int) $page->ID;
	}

	$id = wp_insert_post(
		wp_slash(
			array(
				'post_type'      => 'page',
				'post_status'    => 'publish',
				'post_name'      => $name,
				'post_title'     => $title,
				'post_content'   => $content,
				'post_parent'    => $parent,
				'menu_order'     => $order,
				'comment_status' => 'closed',
				'ping_status'    => 'closed',
			)
		)
	);
	if ( is_wp_error( $id ) ) {
		WP_CLI::error( 'Failed to create page ' . $slug . ': ' . $id->get_error_message() );
	}
	update_post_meta( $id, '_anw_seeded', 1 );
	WP_CLI::log( "  created page: {$title} (/{$slug}/)" );
	return (int) $id;
}

WP_CLI::log( 'Seeding pages ...' );

// array( path, title, content file, menu order, parent path or '' ).
$anw_pages = array(
	array( 'home', 'Home', null, 1, '' ),
	array( 'about', 'About Us', 'pages/about.html', 2, '' ),
	array( 'about/our-team', 'Our Team', 'pages/our-team.html', 3, 'about' ),
	array( 'about/shariah-college', "Imam Nawawi Shari'ah College", 'pages/shariah-college.html', 4, 'about' ),
	array( 'about/institute', 'Institute for Islamic Thought', 'pages/institute.html', 5, 'about' ),
	array( 'about/women', 'Women and Al Nawawi Centre', 'pages/women.html', 6, 'about' ),
	array( 'about/youth', 'Empowering Youth', 'pages/youth.html', 7, 'about' ),
	array( 'about/faq', 'Frequently Asked Questions', 'pages/faq.html', 8, 'about' ),
	array( 'programs', 'Programs', 'pages/programs.html', 10, '' ),
	array( 'programs/lessons', 'Weekly Lessons', 'pages/lessons.html', 11, 'programs' ),
	array( 'programs/quran-college', 'Quran College', 'pages/quran-college.html', 12, 'programs' ),
	array( 'programs/halaqa', 'Junior Halaqa', 'pages/halaqa.html', 13, 'programs' ),
	array( 'news', 'News & Updates', 'pages/news.html', 20, '' ),
	array( 'donate', 'Donate', 'pages/donate.html', 30, '' ),
	array( 'contact', 'Contact', 'pages/contact.html', 40, '' ),
	array( 'privacy-policy', 'Privacy Policy', 'pages/privacy-policy.html', 50, '' ),
);

$anw_page_ids = array();
foreach ( $anw_pages as $anw_page ) {
	list( $anw_path, $anw_title, $anw_file, $anw_order, $anw_parent_path ) = $anw_page;
	$anw_parent_id = $anw_parent_path && isset( $anw_page_ids[ $anw_parent_path ] ) ? $anw_page_ids[ $anw_parent_path ] : 0;
	$anw_page_ids[ $anw_path ] = anw_seed_page( $anw_path, $anw_title, $anw_file, $anw_order, $anw_force, $anw_parent_id );
}

// Remove pages that were created by an earlier version of this seeder and are
// no longer part of the site (for example the placeholder Events page).
$anw_seeded_pages = get_posts(
	array(
		'post_type'      => 'page',
		'post_status'    => 'any',
		'posts_per_page' => -1,
		'fields'         => 'ids',
		'meta_key'       => '_anw_seeded',
		'meta_value'     => 1,
	)
);
foreach ( $anw_seeded_pages as $anw_seeded_page_id ) {
	if ( ! in_array( (int) $anw_seeded_page_id, array_map( 'intval', $anw_page_ids ), true ) ) {
		wp_delete_post( $anw_seeded_page_id, true );
		WP_CLI::log( '  removed obsolete seeded page #' . $anw_seeded_page_id );
	}
}

// Remove the WordPress defaults ("Sample Page" and "Hello world!") so the
// site starts clean. Only pages/posts that were not created by this seeder
// are removed.
$anw_sample_page = get_page_by_path( 'sample-page', OBJECT, 'page' );
if ( $anw_sample_page && ! get_post_meta( $anw_sample_page->ID, '_anw_seeded', true ) ) {
	wp_delete_post( $anw_sample_page->ID, true );
	WP_CLI::log( '  removed WordPress default page: Sample Page' );
}
$anw_hello_post = get_page_by_path( 'hello-world', OBJECT, 'post' );
if ( $anw_hello_post && ! get_post_meta( $anw_hello_post->ID, '_anw_seeded', true ) ) {
	$anw_hello_comments = get_comments( array( 'post_id' => $anw_hello_post->ID, 'fields' => 'ids' ) );
	foreach ( $anw_hello_comments as $anw_comment_id ) {
		wp_delete_comment( (int) $anw_comment_id, true );
	}
	wp_delete_post( $anw_hello_post->ID, true );
	WP_CLI::log( '  removed WordPress default post: Hello world!' );
}

// ---------------------------------------------------------------------------
// Site identity and reading settings
// ---------------------------------------------------------------------------
$anw_site_title   = getenv( 'SITE_TITLE' ) ?: 'Al Nawawi Centre';
$anw_site_tagline = getenv( 'SITE_TAGLINE' ) ?: 'A new home for Islam in Australia';

update_option( 'blogname', $anw_site_title );
update_option( 'blogdescription', $anw_site_tagline );
update_option( 'show_on_front', 'page' );
update_option( 'page_on_front', $anw_page_ids['home'] );
update_option( 'page_for_posts', 0 );
update_option( 'wp_page_for_privacy_policy', $anw_page_ids['privacy-policy'] );
update_option( 'default_comment_status', 'closed' );
update_option( 'default_ping_status', 'closed' );
update_option( 'default_pingback_flag', 0 );
update_option( 'date_format', 'j F Y' );
update_option( 'time_format', 'H:i' );

// Centre settings (plugin defaults + real contact details). Do not overwrite
// details the site owner has already saved unless SEED_FORCE=1 is set.
$anw_default_settings = function_exists( 'anw_default_settings' )
	? anw_default_settings()
	: array(
		'address' => '',
		'phone'   => '',
		'email'   => get_option( 'admin_email' ),
	);
$anw_saved_settings = get_option( 'anw_settings', array() );
if ( $anw_force || empty( $anw_saved_settings ) ) {
	$anw_settings = array_merge(
		$anw_default_settings,
		is_array( $anw_saved_settings ) ? $anw_saved_settings : array(),
		array(
			'address' => '10 Gurney Road, Chester Hill, NSW 2162, Australia',
			'email'   => 'info@alnawawicentre.org.au',
		)
	);
	update_option( 'anw_settings', $anw_settings );
	WP_CLI::log( '  saved Centre contact settings.' );
}

global $wp_rewrite;
$wp_rewrite->set_permalink_structure( '/%postname%/' );
$wp_rewrite->flush_rules( true );
update_option( 'permalink_structure', '/%postname%/' );

// ---------------------------------------------------------------------------
// Programs (Al Nawawi Core plugin custom post type)
// ---------------------------------------------------------------------------
WP_CLI::log( 'Seeding programs ...' );

$anw_programs = array(
	array(
		'slug'      => 'weekly-lessons',
		'title'     => 'Weekly Lessons',
		'summary'   => 'Weekly lessons in English and Arabic for the whole family, including tafsir, sirah, sisters’ halaqas and Arabic classes for women.',
		'link'      => '/programs/lessons/',
		'link_text' => 'View lessons',
		'order'     => 1,
	),
	array(
		'slug'      => 'quran-college',
		'title'     => 'Quran College',
		'summary'   => 'Qur’an classes for kids and adults at all levels: fluency, memorisation and tajweed, with segregated classes.',
		'link'      => '/programs/quran-college/',
		'link_text' => 'View Quran College',
		'order'     => 2,
	),
	array(
		'slug'      => 'junior-halaqa',
		'title'     => 'Junior Halaqa',
		'summary'   => 'Fortnightly halaqas for teen girls and boys, plus Circle of Light for faith and self-development.',
		'link'      => '/programs/halaqa/',
		'link_text' => 'View Junior Halaqa',
		'order'     => 3,
	),
);

$anw_program_ids = array();
foreach ( $anw_programs as $anw_program ) {
	$anw_existing = get_page_by_path( $anw_program['slug'], OBJECT, 'anw_program' );
	$anw_fields   = array(
		'post_title'   => $anw_program['title'],
		'post_content' => '<p>' . esc_html( $anw_program['summary'] ) . '</p>',
		'menu_order'   => (int) $anw_program['order'],
	);

	if ( $anw_existing ) {
		if ( $anw_force ) {
			$anw_fields['ID'] = $anw_existing->ID;
			wp_update_post( wp_slash( $anw_fields ) );
			update_post_meta( $anw_existing->ID, '_anw_program_summary', $anw_program['summary'] );
			update_post_meta( $anw_existing->ID, '_anw_program_link', $anw_program['link'] );
			update_post_meta( $anw_existing->ID, '_anw_program_link_text', $anw_program['link_text'] );
			WP_CLI::log( "  updated program: {$anw_program['title']}" );
		} else {
			WP_CLI::log( "  exists, skipped: {$anw_program['title']}" );
		}
		$anw_program_ids[] = (int) $anw_existing->ID;
		continue;
	}

	$anw_program_id = wp_insert_post(
		wp_slash(
			array_merge(
				$anw_fields,
				array(
					'post_type'      => 'anw_program',
					'post_status'    => 'publish',
					'post_name'      => $anw_program['slug'],
					'comment_status' => 'closed',
					'ping_status'    => 'closed',
				)
			)
		)
	);
	if ( is_wp_error( $anw_program_id ) ) {
		WP_CLI::error( 'Failed to create program ' . $anw_program['slug'] . ': ' . $anw_program_id->get_error_message() );
	}
	update_post_meta( $anw_program_id, '_anw_seeded', 1 );
	update_post_meta( $anw_program_id, '_anw_program_summary', $anw_program['summary'] );
	update_post_meta( $anw_program_id, '_anw_program_link', $anw_program['link'] );
	update_post_meta( $anw_program_id, '_anw_program_link_text', $anw_program['link_text'] );
	$anw_program_ids[] = (int) $anw_program_id;
	WP_CLI::log( "  created program: {$anw_program['title']}" );
}

// Remove seeded programs that are no longer part of the starter set.
$anw_seeded_programs = get_posts(
	array(
		'post_type'      => 'anw_program',
		'post_status'    => 'any',
		'posts_per_page' => -1,
		'fields'         => 'ids',
		'meta_key'       => '_anw_seeded',
		'meta_value'     => 1,
	)
);
foreach ( $anw_seeded_programs as $anw_seeded_program_id ) {
	if ( ! in_array( (int) $anw_seeded_program_id, $anw_program_ids, true ) ) {
		wp_delete_post( $anw_seeded_program_id, true );
		WP_CLI::log( '  removed obsolete seeded program #' . $anw_seeded_program_id );
	}
}

// ---------------------------------------------------------------------------
// Categories and starter posts
// ---------------------------------------------------------------------------
WP_CLI::log( 'Seeding categories and starter posts ...' );

$anw_news_term = term_exists( 'News', 'category' );
if ( ! $anw_news_term ) {
	$anw_news_term = wp_insert_term( 'News', 'category' );
}
$anw_news_cat_id = 0;
if ( ! is_wp_error( $anw_news_term ) && $anw_news_term ) {
	$anw_news_cat_id = (int) ( is_array( $anw_news_term ) ? $anw_news_term['term_id'] : $anw_news_term );
	if ( $anw_news_cat_id > 0 ) {
		update_option( 'default_category', $anw_news_cat_id );
	}
}

$anw_posts = array(
	array( 'the-nawawi-centre-enters-exciting-stage-2', 'Al Nawawi Centre Enters Exciting Stage 2', 'posts/stage-2.html' ),
	array( 'the-daily-protection-we-need-morning-evening-adhkar-downloadable', 'The Daily Protection We Need – Morning & Evening Adhkar', 'posts/adhkar.html' ),
	array( 'making-the-perfect-dua-a-downloadable-guide-to-power-your-prayer', "Making the Perfect Du'a – A Guide to Power your Prayer", 'posts/dua.html' ),
	array( 'the-ultimate-ramadan-planner-for-2021', 'The Ultimate Ramadan Planner', 'posts/ramadan-planner.html' ),
);

$anw_post_ids = array();
foreach ( $anw_posts as $anw_post ) {
	list( $anw_slug, $anw_title, $anw_file ) = $anw_post;
	$anw_content = anw_seed_read_content( $anw_file );
	$anw_existing = get_page_by_path( $anw_slug, OBJECT, 'post' );

	if ( $anw_existing ) {
		if ( $anw_force ) {
			wp_update_post(
				wp_slash(
					array(
						'ID'           => $anw_existing->ID,
						'post_title'   => $anw_title,
						'post_content' => $anw_content,
					)
				)
			);
			WP_CLI::log( "  updated post: {$anw_title}" );
		} else {
			WP_CLI::log( "  exists, skipped: {$anw_title}" );
		}
		$anw_post_ids[] = (int) $anw_existing->ID;
		continue;
	}

	$anw_post_id = wp_insert_post(
		wp_slash(
			array(
				'post_type'      => 'post',
				'post_status'    => 'publish',
				'post_name'      => $anw_slug,
				'post_title'     => $anw_title,
				'post_content'   => $anw_content,
				'post_category'  => $anw_news_cat_id ? array( $anw_news_cat_id ) : array(),
				'comment_status' => 'closed',
				'ping_status'    => 'closed',
			)
		)
	);
	if ( is_wp_error( $anw_post_id ) ) {
		WP_CLI::error( 'Failed to create post ' . $anw_slug . ': ' . $anw_post_id->get_error_message() );
	}
	update_post_meta( $anw_post_id, '_anw_seeded', 1 );
	$anw_post_ids[] = (int) $anw_post_id;
	WP_CLI::log( "  created post: {$anw_title}" );
}

// Remove older placeholder posts created by this seeder.
$anw_seeded_posts = get_posts(
	array(
		'post_type'      => 'post',
		'post_status'    => 'any',
		'posts_per_page' => -1,
		'fields'         => 'ids',
		'meta_key'       => '_anw_seeded',
		'meta_value'     => 1,
	)
);
foreach ( $anw_seeded_posts as $anw_seeded_post_id ) {
	if ( ! in_array( (int) $anw_seeded_post_id, $anw_post_ids, true ) ) {
		wp_delete_post( $anw_seeded_post_id, true );
		WP_CLI::log( '  removed obsolete seeded post #' . $anw_seeded_post_id );
	}
}

flush_rewrite_rules( true );
WP_CLI::success( 'Starter content seeded.' );
