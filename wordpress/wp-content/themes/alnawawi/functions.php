<?php
/**
 * Al Nawawi Centre theme functions.
 *
 * The theme is intentionally dependency-free: core blocks only, no page
 * builder and no external fonts or scripts, so it can be moved to any
 * WordPress host without extra setup.
 *
 * @package AlNawawiTheme
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Theme setup.
 *
 * @return void
 */
function alnawawi_theme_setup() {
	add_theme_support( 'wp-block-styles' );
	add_theme_support( 'responsive-embeds' );
	add_theme_support( 'editor-styles' );
	add_theme_support( 'html5', array( 'search-form', 'comment-form', 'comment-list', 'gallery', 'caption', 'style', 'script' ) );
	add_editor_style( 'style.css' );
}
add_action( 'after_setup_theme', 'alnawawi_theme_setup' );

/**
 * Front-end styles.
 *
 * @return void
 */
function alnawawi_enqueue_assets() {
	wp_enqueue_style(
		'alnawawi-style',
		get_stylesheet_uri(),
		array(),
		wp_get_theme()->get( 'Version' )
	);
}
add_action( 'wp_enqueue_scripts', 'alnawawi_enqueue_assets' );
