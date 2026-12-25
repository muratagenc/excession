# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
complete -c exc -n '__fish_use_subcommand' -a 'run check explain hw'
complete -c exc -n '__fish_seen_subcommand_from run check' -a '(__fish_complete_path)'
complete -c exc -n '__fish_seen_subcommand_from check' -l format -a 'text json'
complete -c exc -n '__fish_seen_subcommand_from hw' -l json -l explain -l no-save
complete -c exc -l version
