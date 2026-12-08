#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Exercise the production USB mouse/keyboard open and retry (native/hw_pad.c) without the PS4 SDK:
an open that gives no handle is tried again about once a second, a missing initial user is asked for
again, a device that opened is never reopened, and a failing keyboard read is logged once per run."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "native/hw_pad.c").read_text()


def function(name):
    match = re.search(r"^static (?:void|int) " + name + r"\([^;]*?\)\n\{", source, re.M)
    assert match, name
    at = source.index("{", match.start()) + 1
    depth = 1
    while depth:
        depth += (source[at] == "{") - (source[at] == "}")
        at += 1
    return source[match.start():at]


def declaration(prefix):
    start = source.index(prefix)
    return source[start:source.index("\n", start) + 1]


code = r'''#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef struct {uint64_t timestamp;bool connected;uint32_t buttons;int32_t x,y,wheel,tilt;uint8_t reserve[8];} PwMouseData;
typedef struct {uint8_t flag;uint8_t reserve[7];} PwMouseOpenParam;
typedef struct {uint32_t timestamp;uint8_t padding[12];int32_t unk1,nkeys;uint32_t locks,mods;uint16_t keycodes[32];} OrbisKeyboardData;
enum {ORBIS_SYSMODULE_MOUSE=1,ORBIS_SYSMODULE_KEYBOARD=2,ORBIS_SYSMODULE_INTERNAL_KEYBOARD=3};
''' + declaration("enum {USB_RETRY_READS=") + r'''
static int mouse=-1,keyboard=-1,input_user=-1;
static int32_t (*mouse_init)(void);
static int32_t (*mouse_open)(int32_t,int32_t,int32_t,PwMouseOpenParam *);
static int32_t (*mouse_read)(int32_t,PwMouseData *,int32_t);
static int32_t (*keyboard_init)(void);
static int32_t (*keyboard_open)(int32_t,int32_t,int32_t,void *);
static int32_t (*keyboard_read)(int32_t,OrbisKeyboardData *);
static int usb_mouse_ready,usb_keyboard_ready;
/* the console: which calls fail, and what each call saw */
static int mouse_failures,keyboard_failures,user_failures,mouse_opens,keyboard_opens,user_asks,inits;
static int opened_user=-2,read_rc,keyboard_module=1;
static uint16_t pressed;static unsigned pushes;
static int32_t stub_init(void){++inits;return 0;}
static int32_t stub_mouse_open(int32_t user,int32_t a,int32_t b,PwMouseOpenParam *p)
{(void)a;(void)b;assert(p && p->flag==1);++mouse_opens;opened_user=user;if(user<0)return (int32_t)0x80df0002;return mouse_failures-->0?(int32_t)0x80df0001:0x100;}
static int32_t stub_keyboard_open(int32_t user,int32_t a,int32_t b,void *p)
{(void)a;(void)b;(void)p;++keyboard_opens;opened_user=user;if(user<0)return (int32_t)0x80d40002;return keyboard_failures-->0?(int32_t)0x80d40001:0x200;}
static int32_t stub_mouse_read(int32_t h,PwMouseData *d,int32_t n){(void)h;(void)d;(void)n;return 0;}
static int32_t stub_keyboard_read(int32_t h,OrbisKeyboardData *d)
{assert(h==keyboard);if(read_rc)return read_rc;if(pressed){d->nkeys=1;d->keycodes[0]=pressed;}return 0;}
static int sceUserServiceGetInitialUser(int *user){++user_asks;if(user_failures-->0)return (int)0x80960009;*user=7;return 0;}
static int load_library(const char *name,unsigned sysmodule,int internal)
{(void)name;(void)internal;return sysmodule==ORBIS_SYSMODULE_MOUSE?1:keyboard_module;}
static void *symbol(int module,const char *name)
{
 if(module<0) return NULL;
 if(!strcmp(name,"sceMouseInit")||!strcmp(name,"sceKeyboardInit")) return (void *)stub_init;
 if(!strcmp(name,"sceMouseOpen")) return (void *)stub_mouse_open;
 if(!strcmp(name,"sceMouseRead")) return (void *)stub_mouse_read;
 if(!strcmp(name,"sceKeyboardOpen")) return (void *)stub_keyboard_open;
 if(!strcmp(name,"sceKeyboardReadState")) return (void *)stub_keyboard_read;
 return NULL;
}
static const uint32_t modifier_vk[8]={0xa2,0xa0,0xa4,0x5b,0xa3,0xa1,0xa5,0x5c};
static uint32_t hid_to_vk(uint16_t hid){return hid==4?'A':0;}
static int pw_hw_fps_toggle(void){return 0;}
static void push(uint32_t type,uint32_t code,int down,const char *source)
{(void)type;(void)code;(void)down;assert(!strcmp(source,"keyboard"));++pushes;}
''' + function("open_usb_mouse") + function("open_usb_keyboard") + function("open_usb_devices") \
    + function("retry_usb_devices") + function("poll_keyboard") + r'''
static void reset(void)
{
 mouse=keyboard=input_user=-1;usb_mouse_ready=usb_keyboard_ready=0;
 mouse_failures=keyboard_failures=user_failures=mouse_opens=keyboard_opens=user_asks=inits=0;opened_user=-2;keyboard_module=1;
}
/* the input thread's polls 2..last, as poll_input calls them */
static void polls(unsigned first,unsigned last){for(unsigned r=first;r<=last;r++) retry_usb_devices(r);}
int main(void)
{
 /* both open at the start: no retry ever */
 reset();input_user=3;open_usb_devices();
 assert(mouse==0x100 && keyboard==0x200 && opened_user==3 && inits==2);
 polls(2,USB_RETRY_READS*10);
 assert(mouse_opens==1 && keyboard_opens==1);

 /* the keyboard's open fails twice (plugged in late): tried again once a second, then left alone */
 reset();input_user=3;keyboard_failures=2;open_usb_devices();
 assert(mouse==0x100 && keyboard<0 && keyboard_opens==1);
 polls(2,USB_RETRY_READS-1);
 assert(keyboard_opens==1);                        /* nothing before a second has passed */
 polls(USB_RETRY_READS,USB_RETRY_READS);
 assert(keyboard_opens==2 && keyboard<0);
 polls(USB_RETRY_READS+1,USB_RETRY_READS*2);
 assert(keyboard_opens==3 && keyboard==0x200);
 polls(USB_RETRY_READS*2+1,USB_RETRY_READS*20);
 assert(keyboard_opens==3 && mouse_opens==1 && inits==2);  /* init is not repeated, the mouse not reopened */

 /* both fail: both retried on the same poll */
 reset();input_user=3;mouse_failures=1;keyboard_failures=1;open_usb_devices();
 polls(2,USB_RETRY_READS);
 assert(mouse==0x100 && keyboard==0x200 && mouse_opens==2 && keyboard_opens==2);

 /* no initial user at the start: asked for again, and the devices open for that user */
 reset();user_failures=1;open_usb_devices();
 assert(mouse_opens==1 && keyboard_opens==1 && opened_user==-1);
 polls(2,USB_RETRY_READS);
 assert(user_asks==1 && input_user<0 && mouse_opens==1 && keyboard_opens==1);  /* no open without a user */
 polls(USB_RETRY_READS+1,USB_RETRY_READS*2);
 assert(user_asks==2 && input_user==7 && opened_user==7 && mouse==0x100 && keyboard==0x200);

 /* no keyboard library on this console: it is never opened nor retried */
 reset();input_user=3;keyboard_module=-1;open_usb_devices();
 polls(2,USB_RETRY_READS*5);
 assert(keyboard_opens==0 && keyboard<0 && mouse_opens==1);

 /* reads: a failing run is not a key; keys work again once it ends */
 reset();input_user=3;open_usb_devices();
 uint16_t held[32];unsigned held_count=0;uint32_t mods=0;
 pressed=4;assert(poll_keyboard(held,&held_count,&mods) && pushes==1 && held_count==1);
 read_rc=(int)0x80d40004;
 for(int i=0;i<100;i++) assert(!poll_keyboard(held,&held_count,&mods));
 assert(pushes==1 && held_count==1);
 read_rc=0;pressed=0;assert(poll_keyboard(held,&held_count,&mods) && pushes==2 && held_count==0);  /* the release */
 puts("PASS USB mouse/keyboard: open retry each second, user asked again, no reopen once open, failing reads");
 return 0;
}
'''

with tempfile.TemporaryDirectory() as tmp:
    directory = Path(tmp)
    (directory / "check.c").write_text(code)
    subprocess.run(["cc", "-std=gnu11", "-O1", "-g", "-Wall", "-Wextra", "-Werror", "-Wno-unused-function",
                    "-fsanitize=address,undefined", "-fno-sanitize-recover=all",
                    str(directory / "check.c"), "-o", str(directory / "check")], check=True)
    result = subprocess.run([str(directory / "check")], capture_output=True, text=True)
    if result.returncode: print(result.stdout, result.stderr[-3000:]); raise SystemExit(1)
    print(result.stdout.strip())
    log = result.stderr
    # the log: each first attempt, the successful retries, never every failing second
    assert log.count("PWBOOT keyboard_open user=3 attempt=0 handle=0x") >= 1, log
    assert "PWBOOT keyboard_open user=3 attempt=2 handle=0x00000200" in log, log
    assert "attempt=1 handle=0x80d40001" not in log, log
    assert re.search(r"PWBOOT input_user user=7 attempt=\d+\n", log), log
    assert log.count("PWBOOT keyboard_read rc=0x80d40004") == 1, log
    assert log.count("PWBOOT keyboard_read recovered") == 1, log
