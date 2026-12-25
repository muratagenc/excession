#compdef exc
# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
_arguments '1:command:(run check explain hw)' '*:file:_files -g "*.exc"' '--version[show version]' '--format=[diagnostic format]:format:(text json)' '--json[JSON hardware profile]' '--explain[explain error or hardware]' '--no-save[do not save hardware profile]'
