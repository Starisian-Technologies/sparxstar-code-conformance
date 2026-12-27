<?php
/**
 * Conformant file.
 *
 * @package Starisian
 */

declare(strict_types=1);

namespace Starisian\Example;

/**
 * Greets.
 */
final class Clean {
	/**
	 * Names.
	 *
	 * @var array<string, string>
	 */
	private array $names = array();

	/**
	 * Say hello.
	 *
	 * @param string $name  The name.
	 * @param int    $times How often.
	 */
	public function hello( string $name, int $times = 1 ): string {
		if ( 1 === $times && '' !== $name ) {
			$this->names[ $name ] = strtolower( $name );
		} elseif ( $times > 1 ) {
			$name = str_repeat( $name, $times );
		}

		foreach ( $this->names as $key => $value ) {
			echo esc_html( $key . $value );
		}

		while ( $times > 0 ) {
			--$times;
		}

		$join = function ( string $a ) use ( $name ): string {
			return $a . $name;
		};

		return sprintf(
			'%s %s',
			$join( $name ),
			do_action( 'starisian_hello', $name )
		);
	}
}
