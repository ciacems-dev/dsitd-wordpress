<?php
/**
 * Coordonnées de la DSITD (Réglages → Général).
 *
 * @package dsitd
 */

defined( 'ABSPATH' ) || exit;

$adresse = dsitd_coordonnee( 'dsitd_adresse' );
$tel     = dsitd_coordonnee( 'dsitd_telephone' );
$email   = dsitd_coordonnee( 'dsitd_email' );
?>
<ul <?php echo get_block_wrapper_attributes( array( 'class' => 'dsitd-coordonnees' ) ); ?>>
	<?php foreach ( array_filter( array_map( 'trim', explode( "\n", $adresse ) ) ) as $ligne ) : ?>
		<li><?php echo esc_html( $ligne ); ?></li>
	<?php endforeach; ?>
	<?php if ( $tel ) : ?>
		<li>Tél. : <a href="tel:<?php echo esc_attr( preg_replace( '/[^\d+]/', '', $tel ) ); ?>"><?php echo esc_html( $tel ); ?></a></li>
	<?php endif; ?>
	<?php if ( $email ) : ?>
		<li><a href="mailto:<?php echo esc_attr( antispambot( $email ) ); ?>"><?php echo esc_html( antispambot( $email ) ); ?></a></li>
	<?php endif; ?>
</ul>
