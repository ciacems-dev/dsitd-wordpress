<?php
/**
 * Encadré « L'arnaque du mois » : dernière alerte de ce niveau.
 *
 * @package dsitd
 */

defined( 'ABSPATH' ) || exit;

$arnaque = get_posts(
	array(
		'post_type'   => 'dsitd_alerte',
		'numberposts' => 1,
		'meta_key'    => 'dsitd_niveau', // phpcs:ignore WordPress.DB.SlowDBQuery
		'meta_value'  => 'Arnaque du mois', // phpcs:ignore WordPress.DB.SlowDBQuery
	)
);
?>
<div <?php echo get_block_wrapper_attributes( array( 'class' => 'dsitd-arnaque' ) ); ?>>
	<p class="dsitd-arnaque__label">L'arnaque du mois</p>
	<?php if ( $arnaque ) : ?>
		<h3 class="dsitd-arnaque__titre"><a href="<?php echo esc_url( get_permalink( $arnaque[0] ) ); ?>"><?php echo esc_html( get_the_title( $arnaque[0] ) ); ?></a></h3>
		<p><?php echo esc_html( get_the_excerpt( $arnaque[0] ) ); ?></p>
	<?php else : ?>
		<p>Chaque mois, le RSSI décrypte une arnaque réellement reçue au ministère : comment la reconnaître, ce qu'il ne faut pas faire, que faire si l'on s'est fait piéger.</p>
	<?php endif; ?>
</div>
