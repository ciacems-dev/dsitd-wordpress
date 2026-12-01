<?php
/**
 * Carte complète d'une plateforme (liste des plateformes).
 *
 * @package dsitd
 */

defined( 'ABSPATH' ) || exit;

$post_id = (int) ( $block->context['postId'] ?? get_the_ID() );
if ( ! $post_id ) {
	return;
}
$statut  = get_post_meta( $post_id, 'dsitd_statut', true );
$public  = get_post_meta( $post_id, 'dsitd_public', true );
$acces   = get_post_meta( $post_id, 'dsitd_url_acces', true );
$tuto    = get_post_meta( $post_id, 'dsitd_url_tutoriel', true );
$classes = array( 'En production' => 'is-vert', 'Phase pilote' => 'is-orange', 'Accès réservé' => 'is-gris', 'En projet' => 'is-gris' );
$teinte  = $classes[ $statut ] ?? 'is-vert';
$hote    = $acces ? preg_replace( '#^https?://(www\.)?#', '', untrailingslashit( $acces ) ) : '';
?>
<article <?php echo get_block_wrapper_attributes( array( 'class' => 'dsitd-pf-carte ' . $teinte ) ); ?>>
	<div class="dsitd-pf-carte__corps">
		<?php if ( $statut ) : ?>
			<span class="dsitd-etiquette <?php echo esc_attr( $teinte ); ?>"><?php echo esc_html( $statut ); ?></span>
		<?php endif; ?>
		<h2 class="dsitd-pf-carte__titre"><a href="<?php echo esc_url( get_permalink( $post_id ) ); ?>"><?php echo esc_html( get_the_title( $post_id ) ); ?></a></h2>
		<p class="dsitd-pf-carte__resume"><?php echo esc_html( get_the_excerpt( $post_id ) ); ?></p>
		<?php if ( $public ) : ?>
			<p class="dsitd-pf-carte__public"><strong>Pour qui ?</strong> <?php echo esc_html( $public ); ?></p>
		<?php endif; ?>
	</div>
	<div class="dsitd-pf-carte__actions">
		<?php if ( $acces ) : ?>
			<a class="dsitd-bouton" href="<?php echo esc_url( $acces ); ?>" target="_blank" rel="noopener">Accéder — <?php echo esc_html( $hote ); ?><span class="screen-reader-text"> (nouvel onglet)</span></a>
		<?php endif; ?>
		<a href="<?php echo esc_url( get_permalink( $post_id ) ); ?>">Fiche complète<span class="screen-reader-text"> : <?php echo esc_html( get_the_title( $post_id ) ); ?></span></a>
		<?php if ( $tuto ) : ?>
			<a href="<?php echo esc_url( $tuto ); ?>">Tutoriel</a>
		<?php endif; ?>
	</div>
</article>
