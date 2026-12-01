<?php
/**
 * Pastilles de filtre vers les termes d'une taxonomie (« Toutes » + un par terme).
 *
 * @package dsitd
 */

defined( 'ABSPATH' ) || exit;

$taxonomie = sanitize_key( $attributes['taxonomie'] ?? 'dsitd_sujet' );
$tax       = get_taxonomy( $taxonomie );
if ( ! $tax ) {
	return;
}
$termes  = get_terms( array( 'taxonomy' => $taxonomie, 'hide_empty' => true ) );
$type    = $tax->object_type[0] ?? 'post';
$archive = get_post_type_archive_link( $type );
$courant = is_tax( $taxonomie ) ? get_queried_object_id() : 0;
if ( is_wp_error( $termes ) || ! $termes ) {
	return;
}
?>
<nav <?php echo get_block_wrapper_attributes( array( 'class' => 'dsitd-pastilles', 'aria-label' => 'Filtrer par ' . strtolower( $tax->labels->singular_name ) ) ); ?>>
	<a href="<?php echo esc_url( $archive ); ?>"<?php echo $courant ? '' : ' aria-current="page"'; ?>>Toutes</a>
	<?php foreach ( $termes as $t ) : ?>
		<a href="<?php echo esc_url( get_term_link( $t ) ); ?>"<?php echo $courant === $t->term_id ? ' aria-current="page"' : ''; ?>><?php echo esc_html( $t->name ); ?></a>
	<?php endforeach; ?>
</nav>
