#include <fstream>
#pragma once
#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#ifndef NOMINMAX
#define NOMINMAX
#endif
#define _USE_MATH_DEFINES
#include <cmath>
#include <winsock2.h>
#include <ws2tcpip.h>
#include <windows.h>
#include <unistd.h>
#include <fcntl.h>
#include <csignal>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <cerrno>

int win32_open(const char*, int, int = 0600);
int win32_close(int);
ssize_t win32_read(int, void*, size_t);
ssize_t win32_write(int, const void*, size_t);
int win32_flock(int, int);
int win32_unlink(const char*);
int win32_socket(int, int, int);
int win32_bind(int, const struct sockaddr*, socklen_t);
int win32_listen(int, int);
int win32_accept(int, struct sockaddr*, socklen_t*);
int win32_kill(pid_t, int);
pid_t win32_waitpid(pid_t, int*, int);
int win32_execl(const char*, const char*, ...);
pid_t win32_fork(const char* file, int line);
void win32_set_fn_hotkeys_enabled(bool enabled);

#define fork() win32_fork(__FILE__, __LINE__)
#define execl win32_execl
#define kill win32_kill
#define waitpid win32_waitpid

#define LOCK_EX 2
#define LOCK_NB 4
#undef AF_UNIX
#define AF_UNIX 9999
struct sockaddr_un { unsigned short sun_family; char sun_path[108]; };
struct group { char* gr_name; char* gr_passwd; int gr_gid; char** gr_mem; };
inline struct group* getgrnam(const char*) { static group g{const_cast<char*>("razer"),nullptr,0,nullptr}; return &g; }
inline int chown(const char*, int, int) { return 0; }
inline int chmod(const char*, int) { return 0; }

#define open win32_open
#define close win32_close
#define read win32_read
#define write win32_write
#define flock win32_flock
#define unlink win32_unlink
#define socket win32_socket
#define bind win32_bind
#define listen win32_listen
#define accept win32_accept
#endif
