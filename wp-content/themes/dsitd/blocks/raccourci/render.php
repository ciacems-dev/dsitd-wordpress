<?php
/**
 * Raccourci ou chemin mis en avant sur une astuce.
 *
 * @package dsitd
 */

defined( 'ABSPATH' ) || exit;

$post_id   = (int) ( $block->context['postId'] ?? get_the_ID() );
$raccourci = $post_id ? get_post_meta( $post_id, 'dsitd_raccourci', true ) : '';
if ( ! $raccourci ) {
	return;
}
?>
<p <?php echo get_block_wrapper_attributes( array( 'class' => 'dsitd-raccourci' ) ); ?>><?php echo esc_html( $raccourci ); ?></p>
