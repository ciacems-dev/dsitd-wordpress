<?php
/**
 * Lien vers la page Facebook (SIGS) dans la barre du haut.
 *
 * @package dsitd
 */

defined( 'ABSPATH' ) || exit;

$facebook = dsitd_coordonnee( 'dsitd_facebook' );
if ( ! $facebook ) {
	return;
}
?>
<p <?php echo get_block_wrapper_attributes( array( 'class' => 'is-reseaux' ) ); ?>><a href="<?php echo esc_url( $facebook ); ?>" target="_blank" rel="noopener">Facebook SIGS<span class="screen-reader-text"> (nouvel onglet)</span></a></p>
