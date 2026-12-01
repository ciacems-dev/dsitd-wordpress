<?php
/**
 * Source et date d'une alerte cyber.
 *
 * @package dsitd
 */

defined( 'ABSPATH' ) || exit;

$post_id = (int) ( $block->context['postId'] ?? get_the_ID() );
if ( ! $post_id ) {
	return;
}
$source = get_post_meta( $post_id, 'dsitd_source', true );
$date   = get_the_date( 'j F Y', $post_id );
?>
<p <?php echo get_block_wrapper_attributes( array( 'class' => 'dsitd-source' ) ); ?>>
	<?php echo esc_html( ( $source ? 'Source : ' . $source . ' — ' : '' ) . $date ); ?>
</p>
