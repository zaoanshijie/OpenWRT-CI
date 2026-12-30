# SPDX-License-Identifier: MIT
include $(TOPDIR)/rules.mk
PKG_NAME:=socatd
include $(CURDIR)/version.mk
PKG_LICENSE:=MIT
include $(INCLUDE_DIR)/package.mk

define Package/socatd
  SECTION:=net
  CATEGORY:=Network
  TITLE:=socat forwarding manager with embedded Web UI
  DEPENDS:=@(TARGET_mediatek_filogic||TARGET_x86_64) +libstdcpp +libatomic +libgcc +socat
endef

define Package/socatd/conffiles
/etc/config/socatd
endef

define Build/Prepare
	mkdir -p $(PKG_BUILD_DIR)
endef

define Build/Configure
endef

define Build/Compile
endef

define Package/socatd/install
	$(INSTALL_DIR) $(1)/usr/bin $(1)/etc/init.d $(1)/etc/config $(1)/lib/upgrade/keep.d
	$(INSTALL_BIN) ./files/$(BOARD)-$(SUBTARGET).bin $(1)/usr/bin/socatd
	$(INSTALL_BIN) ./files/socatd.init $(1)/etc/init.d/socatd
	$(INSTALL_CONF) ./files/socatd.config $(1)/etc/config/socatd
	$(INSTALL_DATA) ./files/socatd.keep $(1)/lib/upgrade/keep.d/socatd
endef

# procd init prepares per-device runtime data on first start; never embed tokens.
$(eval $(call BuildPackage,socatd))
