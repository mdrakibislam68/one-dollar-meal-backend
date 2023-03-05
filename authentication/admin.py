from django.contrib import admin
from django.contrib.auth.admin import UserAdmin, GroupAdmin
from django.contrib.auth.models import Group
from .forms import AccountCreationForm, AccountChangeForm
from .models import Account


# Register your models here.
class AccountAdmin(UserAdmin):
    add_form = AccountCreationForm
    form = AccountChangeForm
    model = Account
    list_display = ('email', 'is_staff', 'is_active',)
    list_filter = ('email', 'is_staff', 'is_active',)
    fieldsets = (
        (None, {'fields': ('email', 'password', 'first_name', 'last_name', 'gender', 'city', 'state', 'country')}),
        ('Permissions', {'fields': ('is_superuser', 'is_staff', 'is_active', 'wishlist_public_visibility', 'tasted_items_public_visibility')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'first_name', 'last_name', 'password1', 'password2', 'is_staff', 'is_active')}
        ),
    )
    raw_id_fields = ('city', 'state', 'country')
    search_fields = ('email',)
    ordering = ('email',)


admin.site.register(Account, AccountAdmin)
admin.site.unregister(Group)