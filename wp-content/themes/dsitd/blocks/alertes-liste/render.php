<?php
/**
 * Dernières alertes de sécurité (hors « Arnaque du mois »).
 *
 * @package dsitd
 */

defined( 'ABSPATH' ) || exit;

$nombre  = max( 1, min( 10, (int) ( $attributes['nombre'] ?? 3 ) ) );
$alertes = get_posts(
	array(
		'post_type'   => 'dsitd_alerte',
		'numberposts' => $nombre,
		'meta_query'  => array(
			'relation' => 'OR',
			array( 'key' => 'dsitd_niveau', 'compare' => 'NOT EXISTS' ),
			array( 'key' => 'dsitd_niveau', 'value' => 'Arnaque du mois', 'compare' => '!=' ),
		),
	)
);
$classes = array( 'Élevé' => 'is-rouge', 'Moyen' => 'is-rouge-clair', 'Info' => 'is-gris' );
?>
<div <?php echo get_block_wrapper_attributes( array( 'class' => 'dsitd-alertes' ) ); ?>>
	<?php if ( $alertes ) : ?>
		<?php
		foreach ( $alertes as $a ) :
			$niveau = get_post_meta( $a->ID, 'dsitd_niveau', true );
			$source = get_post_meta( $a->ID, 'dsitd_source', true );
			?>
			<article class="dsitd-alerte">
				<?php if ( $niveau ) : ?>
					<span class="dsitd-etiquette dsitd-niveau <?php echo esc_attr( $classes[ $niveau ] ?? 'is-gris' ); ?>"><?php echo esc_html( $niveau ); ?></span>
				<?php endif; ?>
				<div>
					<h3 class="dsitd-alerte__titre"><a href="<?php echo esc_url( get_permalink( $a ) ); ?>"><?php echo esc_html( get_the_title( $a ) ); ?></a></h3>
					<p class="dsitd-alerte__resume"><?php echo esc_html( get_the_excerpt( $a ) ); ?></p>
					<p class="dsitd-source"><?php echo esc_html( ( $source ? 'Source : ' . $source . ' — ' : '' ) . get_the_date( 'j F Y', $a ) ); ?></p>
				</div>
			</article>
		<?php endforeach; ?>
		<p class="dsitd-lien-fort"><a href="<?php echo esc_url( get_post_type_archive_link( 'dsitd_alerte' ) ); ?>">Toutes les alertes</a></p>
	<?php else : ?>
		<p class="dsitd-vide">Aucune alerte en cours. Les alertes relayées du CI-CERT / ANSSI-CI seront publiées ici.</p>
	<?php endif; ?>
</div>
