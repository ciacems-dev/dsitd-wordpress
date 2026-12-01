<?php
/**
 * Date du jour, ex. « Côte d'Ivoire · mercredi 2 décembre 2026 ».
 * Calculée par le serveur (fuseau Africa/Abidjan) puis rafraîchie par le
 * navigateur : la date reste juste même si une page est servie depuis un cache.
 *
 * @package dsitd
 */

defined( 'ABSPATH' ) || exit;

$fuseau = wp_timezone_string() ?: 'Africa/Abidjan';
?>
<span <?php echo get_block_wrapper_attributes( array( 'class' => 'dsitd-date' ) ); ?>>
	Côte d'Ivoire · <time data-dsitd-date data-fuseau="<?php echo esc_attr( $fuseau ); ?>" datetime="<?php echo esc_attr( wp_date( 'Y-m-d' ) ); ?>"><?php echo esc_html( wp_date( 'l j F Y' ) ); ?></time>
</span>
<script>
( function () {
	document.querySelectorAll( 'time[data-dsitd-date]' ).forEach( function ( el ) {
		try {
			var options = { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' };
			if ( /^[A-Za-z_]+\/[A-Za-z_]+/.test( el.dataset.fuseau ) ) { options.timeZone = el.dataset.fuseau; }
			el.textContent = new Intl.DateTimeFormat( 'fr-FR', options ).format( new Date() );
		} catch ( e ) {}
	} );
} )();
</script>
