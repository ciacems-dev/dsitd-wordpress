<?php
/**
 * Coordonnées de la DSITD, modifiables dans Réglages → Général.
 * Utilisées par les blocs dsitd/coordonnees (pied de page, Contact) et dsitd/reseaux (barre du haut).
 *
 * @package dsitd
 */

defined( 'ABSPATH' ) || exit;

/**
 * Champs et valeurs par défaut.
 */
function dsitd_coordonnees_champs(): array {
	return array(
		'dsitd_adresse'   => array( 'Adresse', "Cité administrative, Tour A\nPlateau, Abidjan — Côte d'Ivoire", 'textarea' ),
		'dsitd_telephone' => array( 'Téléphone', '+225 07 79 32 85 48', 'text' ),
		'dsitd_email'     => array( 'E-mail', 'dsi.sportci@gmail.com', 'email' ),
		'dsitd_facebook'  => array( 'Page Facebook (SIGS)', 'https://www.facebook.com/share/1CdvWHiMAk/', 'url' ),
	);
}

/**
 * Valeur d'une coordonnée (option enregistrée, sinon valeur par défaut).
 */
function dsitd_coordonnee( string $cle ): string {
	$champs = dsitd_coordonnees_champs();
	return (string) get_option( $cle, $champs[ $cle ][1] ?? '' );
}

add_action(
	'init',
	function () {
		foreach ( dsitd_coordonnees_champs() as $cle => list( $libelle, $defaut, $type ) ) {
			register_setting(
				'general',
				$cle,
				array(
					'type'              => 'string',
					'description'       => $libelle . ' de la DSITD',
					'default'           => $defaut,
					'show_in_rest'      => true,
					'sanitize_callback' => match ( $type ) {
						'email'    => 'sanitize_email',
						'url'      => 'esc_url_raw',
						'textarea' => 'sanitize_textarea_field',
						default    => 'sanitize_text_field',
					},
				)
			);
		}
	}
);

add_action(
	'admin_init',
	function () {
		add_settings_section(
			'dsitd_coordonnees',
			'Coordonnées de la DSITD',
			fn() => print( '<p>Affichées dans le pied de page, la page Contact et la barre du haut du site.</p>' ),
			'general'
		);
		foreach ( dsitd_coordonnees_champs() as $cle => list( $libelle, , $type ) ) {
			add_settings_field(
				$cle,
				$libelle,
				function () use ( $cle, $type ) {
					$valeur = dsitd_coordonnee( $cle );
					if ( 'textarea' === $type ) {
						printf( '<textarea name="%1$s" id="%1$s" rows="3" class="regular-text">%2$s</textarea>', esc_attr( $cle ), esc_textarea( $valeur ) );
					} else {
						printf( '<input type="%3$s" name="%1$s" id="%1$s" value="%2$s" class="regular-text">', esc_attr( $cle ), esc_attr( $valeur ), esc_attr( 'email' === $type ? 'email' : ( 'url' === $type ? 'url' : 'text' ) ) );
					}
				},
				'general',
				'dsitd_coordonnees',
				array( 'label_for' => $cle )
			);
		}
	}
);
