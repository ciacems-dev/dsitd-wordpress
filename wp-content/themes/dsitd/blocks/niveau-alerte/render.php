<?php
/**
 * Étiquette de niveau d'une alerte cyber.
 *
 * @package dsitd
 */

defined( 'ABSPATH' ) || exit;

$post_id = (int) ( $block->context['postId'] ?? get_the_ID() );
$niveau  = $post_id ? get_post_meta( $post_id, 'dsitd_niveau', true ) : '';
if ( ! $niveau ) {
	return;
}
$classes = array( 'Élevé' => 'is-rouge', 'Moyen' => 'is-rouge-clair', 'Info' => 'is-gris', 'Arnaque du mois' => 'is-vert' );
?>
<span <?php echo get_block_wrapper_attributes( array( 'class' => 'dsitd-etiquette dsitd-niveau ' . ( $classes[ $niveau ] ?? 'is-gris' ) ) ); ?>><?php echo esc_html( $niveau ); ?></span>
