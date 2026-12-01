<?php
/**
 * Réglages d'extensions exposés à l'API REST (administrateurs uniquement),
 * pour pouvoir les configurer par script (scripts/securite.py).
 *
 * @package dsitd
 */

defined( 'ABSPATH' ) || exit;

add_action(
	'rest_api_init',
	function () {
		// WPS Hide Login : adresse de la page de connexion.
		if ( defined( 'WPS_HIDE_LOGIN_VERSION' ) || class_exists( '\WPS\WPS_Hide_Login\Plugin' ) ) {
			register_setting(
				'general',
				'whl_page',
				array(
					'type'              => 'string',
					'description'       => 'Adresse de la page de connexion (WPS Hide Login)',
					'show_in_rest'      => true,
					'sanitize_callback' => 'sanitize_title_with_dashes',
				)
			);
		}
	}
);

// Rôle « Agent du ministère » pour l'Espace agents (lecture seule).
add_action(
	'init',
	function () {
		if ( ! get_role( 'dsitd_agent' ) ) {
			add_role( 'dsitd_agent', 'Agent du ministère', array( 'read' => true ) );
		}
	}
);

// Members : rôles autorisés à voir une page (méta multiple _members_access_role), modifiables par l'API.
add_action(
	'init',
	function () {
		if ( ! function_exists( 'members_plugin' ) ) {
			return;
		}
		register_post_meta(
			'page',
			'_members_access_role',
			array(
				'type'          => 'string',
				'single'        => false,
				'show_in_rest'  => true,
				'auth_callback' => fn() => current_user_can( 'edit_pages' ),
			)
		);
	}
);

// Members : message affiché aux visiteurs non autorisés sur une page réservée.
add_filter(
	'members_post_error_message',
	function () {
		$connexion = esc_url( wp_login_url( get_permalink() ) );
		return '<div class="members-access-error dsitd-acces-reserve">'
			. '<p><strong>Contenu réservé aux agents du Ministère des Sports.</strong></p>'
			. '<p>Connectez-vous avec votre compte pour y accéder, ou <a href="/services/#compte">demandez un accès</a>.</p>'
			. '<p><a class="dsitd-bouton" href="' . $connexion . '">Se connecter</a></p>'
			. '</div>';
	}
);
