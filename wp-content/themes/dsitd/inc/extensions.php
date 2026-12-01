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
