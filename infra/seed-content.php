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
 * @param string      $slug  Page slug.
 * @param string      $title Page title.
 * @param string|null $file  Content file relative to content/ (null = empty).
 * @param int         $order Menu order.
 * @param bool        $force Whether to overwrite existing content.
 * @return int Page ID.
 */
function anw_seed_page( $slug, $title, $file, $order, $force ) {
	$content = $file ? anw_seed_read_content( $file ) : '';
	$page    = get_page_by_path( $slug, OBJECT, 'page' );

	if ( $page ) {
		$already_seeded = (bool) get_post_meta( $page->ID, '_anw_seeded', true );
		if ( $force || ! $already_seeded ) {
			// Page exists but was not created by this seeder (for example the
			// draft Privacy Policy page that WordPress creates automatically).
			wp_update_post(
				wp_slash(
					array(
						'ID'           => $page->ID,
						'post_title'   => $title,
						'post_content' => $content,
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
				'post_name'      => $slug,
				'post_title'     => $title,
				'post_content'   => $content,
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

$anw_pages = array(
	array( 'home', 'Home', null, 1 ),
	array( 'about', 'About Us', 'pages/about.html', 2 ),
	array( 'programs', 'Programs', 'pages/programs.html', 3 ),
	array( 'prayer-times', 'Prayer Times', 'pages/prayer-times.html', 4 ),
	array( 'events', 'Events & News', 'pages/events.html', 5 ),
	array( 'donate', 'Donate', 'pages/donate.html', 6 ),
	array( 'contact', 'Contact', 'pages/contact.html', 7 ),
	array( 'privacy-policy', 'Privacy Policy', 'pages/privacy-policy.html', 8 ),
);

$anw_page_ids = array();
foreach ( $anw_pages as $anw_page ) {
	$anw_page_ids[ $anw_page[0] ] = anw_seed_page( $anw_page[0], $anw_page[1], $anw_page[2], $anw_page[3], $anw_force );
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
$anw_site_tagline = getenv( 'SITE_TAGLINE' ) ?: 'Faith, knowledge and community';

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

global $wp_rewrite;
$wp_rewrite->set_permalink_structure( '/%postname%/' );
$wp_rewrite->flush_rules( true );
update_option( 'permalink_structure', '/%postname%/' );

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
	array( 'welcome-to-al-nawawi-centre', 'Welcome to Al Nawawi Centre', 'posts/welcome.html' ),
	array( 'quran-and-islamic-studies-classes', "Qur'an and Islamic studies classes", 'posts/quran-classes.html' ),
	array( 'supporting-our-community', 'Supporting our community', 'posts/community-support.html' ),
);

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
	WP_CLI::log( "  created post: {$anw_title}" );
}

flush_rewrite_rules( true );
WP_CLI::success( 'Starter content seeded.' );
