%global optflags %{optflags} -Oz

Summary:	A text file browser similar to more, but better
Name:		less
Version:	718
Release:	1
License:	GPLv3+ or BSD-like
Group:		File tools
Url:		https://www.greenwoodsoftware.com/less
# Git tag archive. Greenwood does not publish a release tarball for this
# version; prep generates the files the release tarball would contain.
Source0:	https://github.com/gwsw/less/archive/v%{version}/less-%{version}.tar.gz
Patch0:		less-382-fixline.patch
BuildRequires:	autoconf
BuildRequires:	perl
BuildRequires:	pkgconfig(ncursesw)
BuildSystem:	autotools

%description
The less utility is a text file browser that resembles more, but has
more capabilities.  Less allows you to move backwards in the file as
well as forwards.  Since less doesn't have to read the entire input file
before it starts, less starts up more quickly than text editors (for
example, vi).

You should install less because it is a basic utility for viewing text
files, and you'll use it frequently.

%prep -a
# Some source files have very odd permissions
# that happen to be passed on to the debug package
find . -name "*.[ch]" | xargs chmod 0644

rel=$(awk -F'"' '/char version\[/ { print $2; exit }' version.c)
for base in less lesskey lessecho; do
	sed -e "s;@@VERSION@@;${rel};" -e "s;@@DATE@@;31 Dec 2026;" \
		"${base}.nro.VER" > "${base}.nro"
done
perl mkhelp.pl < less.hlp > help.c
grep -h '^public [^;]*$' \
	main.c screen.c brac.c ch.c charset.c cmdbuf.c \
	command.c cvt.c decode.c edit.c evar.c filename.c forwback.c \
	help.c ifile.c input.c jump.c lesskey_parse.c line.c linenum.c lmsg.c \
	lsystem.c mark.c optfunc.c option.c opttbl.c os.c \
	output.c pattern.c position.c prompt.c search.c signal.c \
	tags.c ttyin.c version.c xbuf.c | sed 's/$/;/' > funcs.h
sed -e "/^ *$(printf '\043')/d" -e '/^ *$/d' -e 's/^ *\([^ ]*\)  *\(.*\)/M(\1,"\2")/' \
	lessmsg lessmsg_int > lessmsg.inc
autoheader
autoconf
chmod +x configure

%conf -p
# Keep a pre-set CFLAGS so the PGO generate/use flags survive.
CFLAGS=$(echo "${CFLAGS:-%{optflags}} -DHAVE_LOCALE" | sed -e 's/-fomit-frame-pointer//g')
export CFLAGS

%install -a
mkdir -p %{buildroot}%{_sysconfdir}/profile.d/
cat << EOF > %{buildroot}%{_sysconfdir}/profile.d/20less.sh
export LESS="-R"
EOF

cat << EOF > %{buildroot}%{_sysconfdir}/profile.d/20less.csh
setenv LESS "-R"
EOF

%pgo
./_OMV_rpm_build/less -f NEWS > /dev/null
./_OMV_rpm_build/less -f README > /dev/null
./_OMV_rpm_build/less -f COPYING > /dev/null

%files
%doc README NEWS
%{_bindir}/*
%{_libexecdir}/*
%doc %{_mandir}/man1/*
%doc %{_mandir}/man5/*
%{_sysconfdir}/profile.d/*
