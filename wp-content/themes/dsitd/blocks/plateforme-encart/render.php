<?php
/**
 * Encadré latéral d'une fiche plateforme.
 *
 * @package dsitd
 */

defined( 'ABSPATH' ) || exit;

$post_id = (int) ( $block->context['postId'] ?? get_the_ID() );
if ( ! $post_id ) {
	return;
}
$public = get_post_meta( $post_id, 'dsitd_public', true );
$acces  = get_post_meta( $post_id, 'dsitd_url_acces', true );
$tuto   = get_post_meta( $post_id, 'dsitd_url_tutoriel', true );
$titre  = get_the_title( $post_id );
$hote   = $acces ? preg_replace( '#^https?://(www\.)?#', '', untrailingslashit( $acces ) ) : '';
?>
<aside <?php echo get_block_wrapper_attributes( array( 'class' => 'dsitd-encart' ) ); ?>>
	<?php if ( $public ) : ?>
		<h2 class="dsitd-encart__titre">Pour qui ?</h2>
		<p><?php echo esc_html( $public ); ?></p>
	<?php endif; ?>
	<?php if ( $acces ) : ?>
		<a class="dsitd-bouton dsitd-bouton--plein" href="<?php echo esc_url( $acces ); ?>" target="_blank" rel="noopener">Accéder à <?php echo esc_html( $titre ); ?> — <?php echo esc_html( $hote ); ?><span class="screen-reader-text"> (nouvel onglet)</span></a>
	<?php endif; ?>
	<ul class="dsitd-encart__liens">
		<?php if ( $tuto ) : ?>
			<li><a href="<?php echo esc_url( $tuto ); ?>">Voir le tutoriel</a></li>
		<?php endif; ?>
		<li><a href="/services/#compte">Demander un compte</a></li>
		<li><a href="/services/#assistance">Signaler un problème</a></li>
	</ul>
</aside>
