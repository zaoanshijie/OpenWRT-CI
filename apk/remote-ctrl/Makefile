# SPDX-License-Identifier: MIT
include $(TOPDIR)/rules.mk
PKG_NAME:=remote-ctrl-server
include $(CURDIR)/version.mk
PKG_LICENSE:=MIT
PKG_FLAGS:=nonshared
include $(INCLUDE_DIR)/package.mk

define Package/remote-ctrl-server
  SECTION:=net
  CATEGORY:=Network
  TITLE:=Remote Ctrl LAN management server
  DEPENDS:=@(TARGET_mediatek_filogic||TARGET_x86_64)
endef

define Build/Prepare
	mkdir -p $(PKG_BUILD_DIR)
endef

define Build/Configure
endef

define Build/Compile
endef

define Package/remote-ctrl-server/install
	$(INSTALL_DIR) $(1)/usr/bin $(1)/etc/init.d $(1)/lib/upgrade/keep.d
	$(INSTALL_BIN) ./files/$(BOARD)-$(SUBTARGET).bin $(1)/usr/bin/remote-ctrl-server
	$(INSTALL_BIN) ./files/remote-ctrl-server.init $(1)/etc/init.d/remote-ctrl-server
	$(INSTALL_DATA) ./files/remote-ctrl-server.keep $(1)/lib/upgrade/keep.d/remote-ctrl-server
endef

$(eval $(call BuildPackage,remote-ctrl-server))
