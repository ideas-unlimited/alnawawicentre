<?php
/**
 * Plugin Name:       Al Nawawi Centre Core
 * Description:       Prayer times, centre contact details, a spam-protected contact form and an enquiry inbox. No third-party services required, so it works on any WordPress host.
 * Version:           1.0.0
 * Requires at least: 6.4
 * Requires PHP:      8.0
 * Author:            Al Nawawi Centre
 * Text Domain:       alnawawi
 * License:           GPL-2.0-or-later
 *
 * @package AlNawawiCore
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'ANW_CORE_VERSION', '1.0.0' );

/* -------------------------------------------------------------------------
 * Settings
 * ---------------------------------------------------------------------- */

/**
 * Default settings for the centre.
 *
 * @return array<string, string>
 */
function anw_default_settings() {
	return array(
		'address'     => '',
		'phone'       => '',
		'email'       => get_option( 'admin_email' ),
		'prayer_note' => '',
		'fajr'        => '',
		'dhuhr'       => '',
		'asr'         => '',
		'maghrib'     => '',
		'isha'        => '',
		'jumuah'      => '',
	);
}

/**
 * Current settings merged with defaults.
 *
 * @return array<string, string>
 */
function anw_get_settings() {
	$saved = get_option( 'anw_settings', array() );
	if ( ! is_array( $saved ) ) {
		$saved = array();
	}
	return wp_parse_args( $saved, anw_default_settings() );
}

/**
 * Register the settings page.
 *
 * @return void
 */
function anw_admin_menu() {
	add_menu_page(
		'Al Nawawi Centre',
		'Al Nawawi Centre',
		'manage_options',
		'anw-settings',
		'anw_render_settings_page',
		'dashicons-building',
		59
	);
}
add_action( 'admin_menu', 'anw_admin_menu' );

/**
 * Register settings, sections and fields.
 *
 * @return void
 */
function anw_register_settings() {
	register_setting(
		'anw_settings_group',
		'anw_settings',
		array(
			'type'              => 'array',
			'sanitize_callback' => 'anw_sanitize_settings',
			'default'           => anw_default_settings(),
		)
	);

	add_settings_section(
		'anw_contact_section',
		'Contact details',
		'anw_contact_section_intro',
		'anw-settings'
	);
	$contact_fields = array(
		'address' => 'Address',
		'phone'   => 'Phone number',
		'email'   => 'Email address',
	);
	foreach ( $contact_fields as $key => $label ) {
		add_settings_field( 'anw_' . $key, $label, 'anw_render_field', 'anw-settings', 'anw_contact_section', array( 'key' => $key, 'label' => $label ) );
	}

	add_settings_section(
		'anw_prayer_section',
		'Prayer times',
		'anw_prayer_section_intro',
		'anw-settings'
	);
	$prayer_fields = array(
		'fajr'        => 'Fajr',
		'dhuhr'       => 'Dhuhr',
		'asr'         => 'Asr',
		'maghrib'     => 'Maghrib',
		'isha'        => 'Isha',
		'jumuah'      => "Jumu'ah",
		'prayer_note' => 'Note shown below the timetable',
	);
	foreach ( $prayer_fields as $key => $label ) {
		add_settings_field( 'anw_' . $key, $label, 'anw_render_field', 'anw-settings', 'anw_prayer_section', array( 'key' => $key, 'label' => $label ) );
	}
}
add_action( 'admin_init', 'anw_register_settings' );

/** @return void */
function anw_contact_section_intro() {
	echo '<p>These details appear wherever the <code>[alnawawi_contact_details]</code> shortcode is used (for example in the footer and on the Contact page).</p>';
}

/** @return void */
function anw_prayer_section_intro() {
	echo '<p>Update these times to match your local timetable. Leave a field empty to hide that row. Use any format you like, for example <code>06:30</code> or <code>6:30 am</code>.</p>';
}

/**
 * Render one settings field.
 *
 * @param array{key:string,label:string} $args Field arguments.
 * @return void
 */
function anw_render_field( $args ) {
	$settings = anw_get_settings();
	$key      = $args['key'];
	$value    = isset( $settings[ $key ] ) ? $settings[ $key ] : '';
	$name     = 'anw_settings[' . $key . ']';
	$id       = 'anw_' . $key;

	switch ( $key ) {
		case 'address':
			printf(
				'<textarea id="%1$s" name="%2$s" rows="3" class="large-text">%3$s</textarea>',
				esc_attr( $id ),
				esc_attr( $name ),
				esc_textarea( $value )
			);
			break;
		case 'email':
			printf(
				'<input id="%1$s" name="%2$s" type="email" class="regular-text" value="%3$s">',
				esc_attr( $id ),
				esc_attr( $name ),
				esc_attr( $value )
			);
			echo '<p class="description">Contact form enquiries are sent here and saved under <strong>Messages</strong>.</p>';
			break;
		case 'prayer_note':
			printf(
				'<textarea id="%1$s" name="%2$s" rows="2" class="large-text">%3$s</textarea>',
				esc_attr( $id ),
				esc_attr( $name ),
				esc_textarea( $value )
			);
			break;
		case 'phone':
			printf(
				'<input id="%1$s" name="%2$s" type="text" class="regular-text" value="%3$s">',
				esc_attr( $id ),
				esc_attr( $name ),
				esc_attr( $value )
			);
			break;
		default:
			printf(
				'<input id="%1$s" name="%2$s" type="text" class="small-text" value="%3$s" placeholder="HH:MM">',
				esc_attr( $id ),
				esc_attr( $name ),
				esc_attr( $value )
			);
			break;
	}
}

/**
 * Sanitize settings before saving.
 *
 * @param mixed $input Raw input.
 * @return array<string, string>
 */
function anw_sanitize_settings( $input ) {
	$defaults = anw_default_settings();
	$clean    = array();
	if ( ! is_array( $input ) ) {
		$input = array();
	}

	foreach ( $defaults as $key => $default ) {
		$value = isset( $input[ $key ] ) ? $input[ $key ] : $default;
		switch ( $key ) {
			case 'address':
				$clean[ $key ] = sanitize_textarea_field( $value );
				break;
			case 'email':
				$email = sanitize_email( $value );
				if ( '' !== trim( (string) $value ) && ! is_email( $email ) ) {
					add_settings_error( 'anw_settings', 'anw_email_invalid', 'The email address was not valid, so the previous email address was kept.' );
					$previous      = anw_get_settings();
					$clean[ $key ] = $previous['email'];
				} else {
					$clean[ $key ] = $email;
				}
				break;
			default:
				$clean[ $key ] = sanitize_text_field( $value );
				break;
		}
	}

	return $clean;
}

/**
 * Render the settings page.
 *
 * @return void
 */
function anw_render_settings_page() {
	if ( ! current_user_can( 'manage_options' ) ) {
		return;
	}
	?>
	<div class="wrap">
		<h1>Al Nawawi Centre Settings</h1>
		<?php settings_errors(); ?>
		<form method="post" action="options.php">
			<?php
			settings_fields( 'anw_settings_group' );
			do_settings_sections( 'anw-settings' );
			submit_button( 'Save settings' );
			?>
		</form>

		<hr>
		<h2>Messages from the contact form</h2>
		<p>
			Every contact form enquiry is saved on this website (and emailed when email delivery is configured).
			<a class="button" href="<?php echo esc_url( admin_url( 'edit.php?post_type=anw_message' ) ); ?>">View Messages</a>
		</p>

		<h2>Shortcodes</h2>
		<p>Paste these into any page or block in the WordPress editor:</p>
		<table class="widefat striped" style="max-width:760px">
			<thead><tr><th>Shortcode</th><th>What it shows</th></tr></thead>
			<tbody>
				<tr><td><code>[alnawawi_prayer_times]</code></td><td>The prayer timetable table.</td></tr>
				<tr><td><code>[alnawawi_contact_details]</code></td><td>Address, phone and email from the fields above.</td></tr>
				<tr><td><code>[alnawawi_contact_form]</code></td><td>The contact / enquiry form.</td></tr>
			</tbody>
		</table>
	</div>
	<?php
}

/* -------------------------------------------------------------------------
 * Shortcodes
 * ---------------------------------------------------------------------- */

/**
 * Prayer times table shortcode.
 *
 * @return string
 */
function anw_shortcode_prayer_times() {
	$settings = anw_get_settings();
	$rows     = array(
		'fajr'    => 'Fajr',
		'dhuhr'   => 'Dhuhr',
		'asr'     => 'Asr',
		'maghrib' => 'Maghrib',
		'isha'    => 'Isha',
		'jumuah'  => "Jumu'ah",
	);

	$html = '<div class="anw-prayer-times">';
	$html .= '<table class="anw-prayer-table">';
	$html .= '<caption class="screen-reader-text">Prayer times</caption>';
	$html .= '<thead><tr><th scope="col">Prayer</th><th scope="col">Time</th></tr></thead><tbody>';
	$shown = 0;
	foreach ( $rows as $key => $label ) {
		$time = trim( (string) $settings[ $key ] );
		if ( '' === $time ) {
			continue;
		}
		$shown++;
		$html .= '<tr class="anw-prayer-row anw-prayer-row--' . esc_attr( $key ) . '">';
		$html .= '<th scope="row">' . esc_html( $label ) . '</th>';
		$html .= '<td>' . esc_html( $time ) . '</td>';
		$html .= '</tr>';
	}
	if ( 0 === $shown ) {
		$html .= '<tr><td colspan="2">Prayer times will be published soon.</td></tr>';
	}
	$html .= '</tbody></table>';
	$note  = trim( (string) $settings['prayer_note'] );
	if ( '' !== $note ) {
		$html .= '<p class="anw-prayer-note">' . esc_html( $note ) . '</p>';
	}
	$html .= '</div>';

	return $html;
}
add_shortcode( 'alnawawi_prayer_times', 'anw_shortcode_prayer_times' );

/**
 * Contact details shortcode.
 *
 * @return string
 */
function anw_shortcode_contact_details() {
	$settings = anw_get_settings();
	$items    = array();

	if ( '' !== trim( (string) $settings['address'] ) ) {
		$items[] = '<li class="anw-contact-address"><span class="anw-contact-label">Address</span> <span class="anw-contact-value">' . nl2br( esc_html( $settings['address'] ) ) . '</span></li>';
	}
	if ( '' !== trim( (string) $settings['phone'] ) ) {
		$phone_digits = preg_replace( '/[^0-9+]/', '', $settings['phone'] );
		$items[]      = '<li class="anw-contact-phone"><span class="anw-contact-label">Phone</span> <a href="tel:' . esc_attr( $phone_digits ) . '">' . esc_html( $settings['phone'] ) . '</a></li>';
	}
	if ( '' !== trim( (string) $settings['email'] ) ) {
		$items[] = '<li class="anw-contact-email"><span class="anw-contact-label">Email</span> <a href="mailto:' . esc_attr( $settings['email'] ) . '">' . esc_html( $settings['email'] ) . '</a></li>';
	}

	if ( empty( $items ) ) {
		return '<p class="anw-contact-empty">Contact details will be added here soon.</p>';
	}

	return '<ul class="anw-contact-list">' . implode( '', $items ) . '</ul>';
}
add_shortcode( 'alnawawi_contact_details', 'anw_shortcode_contact_details' );

/**
 * Footer navigation shortcode: a short list of the main pages.
 *
 * @return string
 */
function anw_shortcode_footer_menu() {
	$links = array(
		'/about/'        => 'About Us',
		'/about/our-team/' => 'Our Team',
		'/programs/'     => 'Programs',
		'/about/faq/'    => 'FAQ',
		'/news/'         => 'News &amp; Updates',
		'/donate/'       => 'Donate',
		'/contact/'      => 'Contact',
	);
	$html = '<ul class="anw-footer__links">';
	foreach ( $links as $path => $label ) {
		$html .= '<li><a href="' . esc_url( home_url( $path ) ) . '">' . $label . '</a></li>';
	}
	$html .= '</ul>';
	return $html;
}
add_shortcode( 'alnawawi_footer_menu', 'anw_shortcode_footer_menu' );

/* -------------------------------------------------------------------------
 * Enquiry inbox (private custom post type)
 * ---------------------------------------------------------------------- */

/**
 * Register the enquiry post type.
 *
 * @return void
 */
function anw_register_message_type() {
	register_post_type(
		'anw_message',
		array(
			'labels'          => array(
				'name'          => 'Messages',
				'singular_name' => 'Message',
				'menu_name'     => 'Messages',
				'all_items'     => 'All Messages',
				'edit_item'     => 'View Message',
				'view_item'     => 'View Message',
				'search_items'  => 'Search Messages',
				'not_found'     => 'No messages yet.',
				'not_found_in_trash' => 'No messages in the bin.',
			),
			'public'          => false,
			'show_ui'         => true,
			'show_in_menu'    => 'anw-settings',
			'show_in_rest'    => false,
			'menu_icon'       => 'dashicons-email-alt',
			'supports'        => array( 'title' ),
			'capability_type' => 'post',
			'capabilities'    => array(
				'create_posts' => 'do_not_allow',
			),
			'map_meta_cap'    => true,
		)
	);
}
add_action( 'init', 'anw_register_message_type' );

/**
 * Add columns to the Messages list.
 *
 * @param array<string, string> $columns Existing columns.
 * @return array<string, string>
 */
function anw_message_columns( $columns ) {
	return array(
		'cb'              => isset( $columns['cb'] ) ? $columns['cb'] : '',
		'title'           => 'Subject / Sender',
		'anw_email'       => 'Email',
		'anw_phone'       => 'Phone',
		'date'            => 'Received',
	);
}
add_filter( 'manage_anw_message_posts_columns', 'anw_message_columns' );

/**
 * Output custom column values.
 *
 * @param string $column  Column name.
 * @param int    $post_id Post ID.
 * @return void
 */
function anw_message_column_content( $column, $post_id ) {
	if ( 'anw_email' === $column ) {
		$email = get_post_meta( $post_id, '_anw_email', true );
		echo $email ? esc_html( $email ) : '—';
	} elseif ( 'anw_phone' === $column ) {
		$phone = get_post_meta( $post_id, '_anw_phone', true );
		echo $phone ? esc_html( $phone ) : '—';
	}
}
add_action( 'manage_anw_message_posts_custom_column', 'anw_message_column_content', 10, 2 );

/**
 * Show full enquiry details when viewing a message.
 *
 * @return void
 */
function anw_add_message_meta_box() {
	add_meta_box( 'anw_message_details', 'Enquiry details', 'anw_render_message_meta_box', 'anw_message', 'normal', 'high' );
}
add_action( 'add_meta_boxes', 'anw_add_message_meta_box' );

/**
 * Render the enquiry details meta box.
 *
 * @param WP_Post $post Message post.
 * @return void
 */
function anw_render_message_meta_box( $post ) {
	$email = get_post_meta( $post->ID, '_anw_email', true );
	$phone = get_post_meta( $post->ID, '_anw_phone', true );
	$ip    = get_post_meta( $post->ID, '_anw_ip', true );
	?>
	<table class="form-table" role="presentation">
		<tbody>
			<tr><th scope="row">From</th><td><?php echo esc_html( $post->post_title ); ?></td></tr>
			<tr><th scope="row">Email</th><td><?php echo $email ? '<a href="mailto:' . esc_attr( $email ) . '">' . esc_html( $email ) . '</a>' : '—'; ?></td></tr>
			<tr><th scope="row">Phone</th><td><?php echo $phone ? esc_html( $phone ) : '—'; ?></td></tr>
			<tr><th scope="row">Received</th><td><?php echo esc_html( get_the_date( 'Y-m-d H:i', $post ) ); ?></td></tr>
			<tr><th scope="row">Sender IP</th><td><?php echo $ip ? esc_html( $ip ) : '—'; ?></td></tr>
		</tbody>
	</table>
	<h3>Message</h3>
	<div style="white-space:pre-wrap; font-size:14px; line-height:1.6; padding:12px; background:#f6f7f7; border:1px solid #dcdcde;">
		<?php echo esc_html( $post->post_content ); ?>
	</div>
	<?php
}

/* -------------------------------------------------------------------------
 * Contact form
 * ---------------------------------------------------------------------- */

/**
 * Best-effort client IP for rate limiting (hashed before storage).
 *
 * @return string
 */
function anw_client_ip() {
	$ip = isset( $_SERVER['REMOTE_ADDR'] ) ? sanitize_text_field( wp_unslash( $_SERVER['REMOTE_ADDR'] ) ) : '';
	return filter_var( $ip, FILTER_VALIDATE_IP ) ? $ip : '0.0.0.0';
}

/**
 * Handle contact form submissions (runs before any output).
 *
 * @return void
 */
function anw_handle_contact_form() {
	if ( 'POST' !== ( isset( $_SERVER['REQUEST_METHOD'] ) ? strtoupper( sanitize_text_field( wp_unslash( $_SERVER['REQUEST_METHOD'] ) ) ) : '' ) ) {
		return;
	}
	if ( ! isset( $_POST['anw_contact_submit'] ) ) {
		return;
	}

	$return = isset( $_POST['anw_return'] ) ? esc_url_raw( wp_unslash( $_POST['anw_return'] ) ) : '';
	$return = wp_validate_redirect( $return, home_url( '/' ) );

	$redirect = function ( $status, $reason = '' ) use ( $return ) {
		$args = array( 'anw_contact' => $status );
		if ( '' !== $reason ) {
			$args['anw_reason'] = $reason;
		}
		wp_safe_redirect( add_query_arg( $args, $return ) . '#anw-contact-form', 303 );
		exit;
	};

	$nonce = isset( $_POST['anw_contact_nonce'] ) ? sanitize_text_field( wp_unslash( $_POST['anw_contact_nonce'] ) ) : '';
	if ( ! wp_verify_nonce( $nonce, 'anw_contact_form' ) ) {
		$redirect( 'error', 'security' );
	}

	// Honeypot: silently pretend success for bots.
	$honeypot = isset( $_POST['anw_website'] ) ? trim( (string) wp_unslash( $_POST['anw_website'] ) ) : '';
	if ( '' !== $honeypot ) {
		$redirect( 'success' );
	}

	$ip        = anw_client_ip();
	$rate_key  = 'anw_cf_' . md5( $ip );
	$rate_lock = get_transient( $rate_key );
	if ( false !== $rate_lock ) {
		$redirect( 'error', 'rate' );
	}

	$name    = isset( $_POST['anw_name'] ) ? sanitize_text_field( wp_unslash( $_POST['anw_name'] ) ) : '';
	$email   = isset( $_POST['anw_email'] ) ? sanitize_email( wp_unslash( $_POST['anw_email'] ) ) : '';
	$phone   = isset( $_POST['anw_phone'] ) ? sanitize_text_field( wp_unslash( $_POST['anw_phone'] ) ) : '';
	$subject = isset( $_POST['anw_subject'] ) ? sanitize_text_field( wp_unslash( $_POST['anw_subject'] ) ) : '';
	$message = isset( $_POST['anw_message'] ) ? sanitize_textarea_field( wp_unslash( $_POST['anw_message'] ) ) : '';

	$name    = trim( $name );
	$subject = trim( $subject );
	$message = trim( $message );

	if ( '' === $name || mb_strlen( $name ) > 100 ) {
		$redirect( 'error', 'validation' );
	}
	if ( '' === $email || ! is_email( $email ) ) {
		$redirect( 'error', 'validation' );
	}
	if ( mb_strlen( $phone ) > 40 || mb_strlen( $subject ) > 150 ) {
		$redirect( 'error', 'validation' );
	}
	if ( mb_strlen( $message ) < 5 || mb_strlen( $message ) > 5000 ) {
		$redirect( 'error', 'validation' );
	}

	$title = sprintf( 'Enquiry from %s', $name );
	if ( '' !== $subject ) {
		$title .= ' — ' . $subject;
	}

	$post_id = wp_insert_post(
		array(
			'post_type'    => 'anw_message',
			'post_status'  => 'publish',
			'post_title'   => $title,
			'post_content' => $message,
			'meta_input'   => array(
				'_anw_email' => $email,
				'_anw_phone' => $phone,
				'_anw_ip'    => $ip,
			),
		),
		true
	);

	if ( is_wp_error( $post_id ) ) {
		$redirect( 'error', 'save' );
	}

	set_transient( $rate_key, 1, 45 );

	// Best-effort email notification. The message is already saved above, so
	// the form still works even when the server cannot send email yet.
	$settings  = anw_get_settings();
	$to        = is_email( $settings['email'] ) ? $settings['email'] : get_option( 'admin_email' );
	$site_name = get_bloginfo( 'name' );
	$mail_subj = sprintf( '[%s] New enquiry from %s', $site_name, $name );
	$mail_body = "You have received a new enquiry through the website contact form.\n\n"
		. 'Name: ' . $name . "\n"
		. 'Email: ' . $email . "\n"
		. 'Phone: ' . ( '' !== $phone ? $phone : '—' ) . "\n"
		. 'Subject: ' . ( '' !== $subject ? $subject : '—' ) . "\n\n"
		. "Message:\n" . $message . "\n\n"
		. 'View all messages: ' . admin_url( 'edit.php?post_type=anw_message' ) . "\n";
	$headers   = array(
		'Content-Type: text/plain; charset=UTF-8',
		'Reply-To: ' . $name . ' <' . $email . '>',
	);
	wp_mail( $to, $mail_subj, $mail_body, $headers );

	$redirect( 'success' );
}
add_action( 'template_redirect', 'anw_handle_contact_form', 1 );

/**
 * Contact form shortcode.
 *
 * @return string
 */
function anw_shortcode_contact_form() {
	$status = isset( $_GET['anw_contact'] ) ? sanitize_key( wp_unslash( $_GET['anw_contact'] ) ) : '';
	$reason = isset( $_GET['anw_reason'] ) ? sanitize_key( wp_unslash( $_GET['anw_reason'] ) ) : '';

	$html = '<div id="anw-contact-form" class="anw-contact-form-wrap">';

	if ( 'success' === $status ) {
		$html .= '<div class="anw-form-notice anw-form-notice--success" role="status">Thank you — your message has been sent. We will get back to you as soon as we can.</div>';
	} elseif ( 'error' === $status ) {
		if ( 'rate' === $reason ) {
			$html .= '<div class="anw-form-notice anw-form-notice--error" role="alert">Please wait a moment before sending another message.</div>';
		} else {
			$html .= '<div class="anw-form-notice anw-form-notice--error" role="alert">Sorry, your message could not be sent. Please check that your name, email address and message are filled in, then try again.</div>';
		}
	}

	$current = get_permalink();
	if ( ! $current ) {
		$current = home_url( add_query_arg( array(), $GLOBALS['wp']->request ?? '' ) );
	}

	$html .= '<form class="anw-contact-form" method="post" action="' . esc_url( $current ) . '#anw-contact-form">';
	$html .= wp_nonce_field( 'anw_contact_form', 'anw_contact_nonce', true, false );
	$html .= '<input type="hidden" name="anw_contact_submit" value="1">';
	$html .= '<input type="hidden" name="anw_return" value="' . esc_attr( $current ) . '">';

	$html .= '<p class="anw-field"><label for="anw_name">Your name <span class="anw-required">*</span></label><input id="anw_name" name="anw_name" type="text" required maxlength="100" autocomplete="name"></p>';
	$html .= '<p class="anw-field"><label for="anw_email">Email address <span class="anw-required">*</span></label><input id="anw_email" name="anw_email" type="email" required maxlength="190" autocomplete="email"></p>';
	$html .= '<p class="anw-field"><label for="anw_phone">Phone number <span class="anw-optional">(optional)</span></label><input id="anw_phone" name="anw_phone" type="tel" maxlength="40" autocomplete="tel"></p>';
	$html .= '<p class="anw-field"><label for="anw_subject">Subject <span class="anw-optional">(optional)</span></label><input id="anw_subject" name="anw_subject" type="text" maxlength="150"></p>';
	$html .= '<p class="anw-field"><label for="anw_message">Message <span class="anw-required">*</span></label><textarea id="anw_message" name="anw_message" rows="6" required maxlength="5000"></textarea></p>';
	$html .= '<p class="anw-hp" aria-hidden="true" style="position:absolute;left:-9999px;height:0;overflow:hidden;"><label for="anw_website">Website</label><input id="anw_website" name="anw_website" type="text" tabindex="-1" autocomplete="off"></p>';
	$html .= '<p class="anw-form-actions"><button type="submit" class="anw-button">Send message</button></p>';
	$html .= '</form>';
	$html .= '<p class="anw-form-privacy">We only use the details you provide to respond to your enquiry.</p>';
	$html .= '</div>';

	return $html;
}
add_shortcode( 'alnawawi_contact_form', 'anw_shortcode_contact_form' );
