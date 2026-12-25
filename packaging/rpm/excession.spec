# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
Name:           excession
Version:        @VERSION@
Release:        1%{?dist}
Summary:        excession programming language toolchain
License:        Apache-2.0 WITH LLVM-exception
URL:            https://github.com/muratagenc/excession
Source0:        https://github.com/muratagenc/excession/archive/refs/tags/v%{version}.tar.gz
Source1:        excession-rpm
BuildArch:      noarch
Requires:       python3 >= 3.10

%description
Statically checked language with exact decimal money, friendly diagnostics,
Python interop, and the excession hardware profiler.

%prep
%setup -q -n excession-%{version}

%build
# Pure Python; no build step.

%install
rm -rf %{buildroot}
mkdir -p %{buildroot}/%{_datadir}/excession %{buildroot}/%{_bindir}
cp -a excession examples %{buildroot}/%{_datadir}/excession/
install -m 0755 %{SOURCE1} %{buildroot}/%{_bindir}/excession
mkdir -p %{buildroot}/%{_mandir}/man1
install -m 0644 packaging/debian/exc.1 %{buildroot}/%{_mandir}/man1/exc.1
gzip -9 %{buildroot}/%{_mandir}/man1/exc.1
mkdir -p %{buildroot}/%{_datadir}/bash-completion/completions
install -m 0644 packaging/debian/exc.bash %{buildroot}/%{_datadir}/bash-completion/completions/excession
mkdir -p %{buildroot}/%{_datadir}/zsh/site-functions
install -m 0644 packaging/debian/exc.zsh %{buildroot}/%{_datadir}/zsh/site-functions/_exc
mkdir -p %{buildroot}/%{_datadir}/fish/vendor_completions.d
install -m 0644 packaging/debian/exc.fish %{buildroot}/%{_datadir}/fish/vendor_completions.d/exc.fish

%check
PYTHONPATH=. python3 -m unittest discover -s tests -t .

%files
%license LICENSE NOTICE AUTHORS.md
%doc README.md
%{_bindir}/excession
%{_datadir}/excession/
%{_mandir}/man1/exc.1.gz
%{_datadir}/bash-completion/completions/excession
%{_datadir}/zsh/site-functions/_exc
%{_datadir}/fish/vendor_completions.d/exc.fish

%changelog
* Thu Jan 01 2026 Murat Ahmet Genc <muratagenc@gmail.com> - @VERSION@-1
- Release @VERSION@; maintainer scripts do not run hardware probes.
